import logging
import os
from pathlib import Path
from fastapi import Query, FastAPI, Depends, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlalchemy import select, delete, text
from sqlalchemy.orm import Session
from pwdlib import PasswordHash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from .db import get_db
from .models import User, Content, Interaction, RecommendationRun
from .recommend import recommend
from .topics import TOPICS, topic_recommend
from .topic_query import resolve_query

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("oneri_atlasi")

app = FastAPI(title="Öneri Atlası API")
origin = (os.getenv("FRONTEND_ORIGIN") or os.getenv("RENDER_EXTERNAL_URL") or "http://localhost:5173").rstrip("/")
app.add_middleware(CORSMiddleware, allow_origins=[origin], allow_credentials=True, allow_methods=["GET", "POST", "PUT", "DELETE"], allow_headers=["Content-Type", "X-CSRF-Token"])


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Beklenmeyen bir sunucu hatası oluştu"})
hasher = PasswordHash.recommended()
serializer = URLSafeTimedSerializer(os.getenv("SESSION_SECRET", "dev-only-change-me"))
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
COOKIE_SAMESITE = os.getenv("COOKIE_SAMESITE", "lax")
CATEGORIES = ("kitap", "film", "dizi", "oyun")
MVP_CATEGORIES = CATEGORIES

class AuthInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class Answers(BaseModel):
    features: list[str] = Field(default_factory=list, max_length=20)
    moods: list[str] = Field(default_factory=list, max_length=10)
    mode: str = "close"
    categories: list[str] = Field(default_factory=lambda: list(CATEGORIES))
    @field_validator("mode")
    @classmethod
    def mode_valid(cls, value):
        if value not in {"close", "discover", "surprise"}: raise ValueError("Geçersiz tercih")
        return value
    @field_validator("categories")
    @classmethod
    def categories_valid(cls, value):
        if not value or not set(value) <= set(CATEGORIES): raise ValueError("Geçersiz kategori")
        return list(dict.fromkeys(value))

class RecommendInput(BaseModel):
    source_ids: list[int] = Field(min_length=1, max_length=5)
    answers: Answers = Field(default_factory=Answers)

class ProfileInput(Answers):
    source_ids: list[int] = Field(default_factory=list, max_length=5)

class FeedbackInput(BaseModel):
    kind: str

def current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("session")
    if not token: raise HTTPException(401, "Giriş yapmalısınız")
    try: user_id = serializer.loads(token, max_age=60 * 60 * 24 * 7)
    except (BadSignature, SignatureExpired): raise HTTPException(401, "Oturum geçersiz")
    user = db.get(User, user_id)
    if not user: raise HTTPException(401, "Kullanıcı bulunamadı")
    return user

def optional_user(request: Request, db: Session):
    try: return current_user(request, db)
    except HTTPException: return None

def csrf(request: Request):
    if request.method in {"POST", "PUT", "DELETE"} and request.cookies.get("session"):
        cookie = request.cookies.get("csrf")
        header = request.headers.get("X-CSRF-Token")
        if not cookie or not header or cookie != header:
            logger.warning("CSRF token mismatch on %s %s", request.method, request.url.path)
            raise HTTPException(403, "CSRF doğrulaması başarısız")
        if request.headers.get("origin") != origin:
            logger.warning("Origin mismatch on %s %s", request.method, request.url.path)
            raise HTTPException(403, "Kaynak doğrulaması başarısız")

def set_cookies(response: Response, user_id: int):
    import secrets
    response.set_cookie("session", serializer.dumps(user_id), httponly=True, secure=COOKIE_SECURE, samesite=COOKIE_SAMESITE, max_age=604800)
    response.set_cookie("csrf", secrets.token_urlsafe(32), httponly=False, secure=COOKIE_SECURE, samesite=COOKIE_SAMESITE, max_age=604800)

VERIFIED_DETAIL_FIELDS = ("imdb_rating", "imdb_rating_source", "imdb_rating_captured_on", "first_air_date", "last_air_date", "season_count", "episode_count", "runtime_status", "main_cast", "episodes_source_url")

def _iso(value):
    return value.isoformat() if hasattr(value, "isoformat") else value

def content_dict(item, detail=False):
    data = {field: getattr(item, field) for field in ("id", "category", "title", "description", "genres", "topics", "themes", "moods", "pace", "audience", "language", "year", "creators", "metadata_source_url", "image_url", "image_credit", "image_source_url", "source", "source_id", "trailer_url")}
    for field in VERIFIED_DETAIL_FIELDS:
        data[field] = _iso(getattr(item, field))
    data["imdb_rating"] = float(item.imdb_rating) if item.imdb_rating is not None else None
    data["main_cast"] = item.main_cast or []
    data["external_links"] = item.external_links or []
    data["episodes"] = (item.episodes or []) if detail else []
    return data

def _check_health(db: Session):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Health check database probe failed")
        raise HTTPException(503, "Veritabanı bağlantısı kurulamadı")
    return {"ok": True, "status": "ok", "database": "ok"}


@app.get("/health")
def root_health(db: Session = Depends(get_db)):
    return _check_health(db)


@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    return _check_health(db)

@app.post("/api/auth/register")
def register(data: AuthInput, response: Response, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)): raise HTTPException(409, "Bu e-posta zaten kayıtlı")
    user = User(email=email, password_hash=hasher.hash(data.password), preferences={})
    db.add(user); db.commit(); db.refresh(user); set_cookies(response, user.id)
    return {"id": user.id, "email": user.email, "preferences": user.preferences}

@app.post("/api/auth/login")
def login(data: AuthInput, response: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not hasher.verify(data.password, user.password_hash): raise HTTPException(401, "E-posta veya şifre hatalı")
    set_cookies(response, user.id)
    return {"id": user.id, "email": user.email, "preferences": user.preferences}

@app.post("/api/auth/logout", dependencies=[Depends(csrf)])
def logout(response: Response):
    response.delete_cookie("session"); response.delete_cookie("csrf")
    return {"ok": True}

@app.get("/api/me")
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    interactions = db.scalars(select(Interaction).where(Interaction.user_id == user.id)).all()
    return {"id": user.id, "email": user.email, "preferences": user.preferences, "favorites": [x.content_id for x in interactions if x.kind == "favorite"], "feedback": {x.content_id: x.kind for x in interactions if x.kind in {"like", "dislike"}}}

@app.get("/api/me/saved")
def saved(user: User = Depends(current_user), db: Session = Depends(get_db)):
    stmt = select(Content).join(Interaction, Interaction.content_id == Content.id).where(Interaction.user_id == user.id, Interaction.kind == "favorite", Content.category.in_(CATEGORIES)).order_by(Content.title, Content.id)
    return [content_dict(x) for x in db.scalars(stmt).all()]

@app.put("/api/me/preferences", dependencies=[Depends(csrf)])
def save_preferences(data: ProfileInput, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if len(set(data.source_ids)) != len(data.source_ids): raise HTTPException(422, "Tekrarlı kaynak")
    if data.source_ids:
        found = db.scalars(select(Content.id).where(Content.id.in_(data.source_ids), Content.category.in_(CATEGORIES))).all()
        if len(found) != len(data.source_ids): raise HTTPException(422, "İçerik bulunamadı")
    user.preferences = data.model_dump()
    db.commit()
    return {"preferences": user.preferences}

@app.get("/api/contents")
def contents(q: str = "", category: str | None = None, db: Session = Depends(get_db)):
    stmt = select(Content).where(Content.category.in_(MVP_CATEGORIES))
    if category:
        if category not in MVP_CATEGORIES: raise HTTPException(422, "Geçersiz kategori")
        stmt = stmt.where(Content.category == category)
    if q: stmt = stmt.where(Content.title.ilike(f"%{q[:80]}%"))
    return [content_dict(x) for x in db.scalars(stmt.order_by(Content.title).limit(500)).all()]

@app.get("/api/contents/{content_id}")
def content_detail(content_id: int, db: Session = Depends(get_db)):
    item = db.get(Content, content_id)
    if not item or item.category not in CATEGORIES: raise HTTPException(404, "İçerik bulunamadı")
    return content_dict(item, detail=True)

def account_memory(user, db, all_contents):
    """Read only this account's explicit signals and latest 20 recommendation requests."""
    if not user:
        return {}, [], []
    interactions = db.scalars(select(Interaction).where(Interaction.user_id == user.id)).all()
    feedback = {row.content_id: row.kind for row in interactions if row.kind in {"like", "dislike"}}
    positive_ids = {row.content_id for row in interactions if row.kind in {"favorite", "like"}}
    remembered = [item for item in all_contents if item.id in positive_ids and feedback.get(item.id) != "dislike"]
    runs = db.scalars(select(RecommendationRun).where(RecommendationRun.user_id == user.id)
                      .order_by(RecommendationRun.created_at.desc(), RecommendationRun.id.desc()).limit(20)).all()
    lookup = {item.id: item for item in all_contents}
    past_answers = []
    for row in runs:
        answers = row.request_data.get("answers", {})
        past_sources = [lookup[item_id] for item_id in row.request_data.get("source_ids", [])
                        if item_id in lookup and feedback.get(item_id) != "dislike"]
        past_answers.append({
            "features": list(set(answers.get("features", [])) | {tag for item in past_sources for tag in item.themes}),
            "moods": list(set(answers.get("moods", [])) | {tag for item in past_sources for tag in item.moods}),
        })
    return feedback, remembered, past_answers

@app.get("/api/contents/{content_id}/recommendations")
def content_recommendations(content_id: int, request: Request, db: Session = Depends(get_db)):
    source = db.get(Content, content_id)
    if not source or source.category not in CATEGORIES: raise HTTPException(404, "İçerik bulunamadı")
    all_contents = db.scalars(select(Content).where(Content.category.in_(CATEGORIES))).all()
    user = optional_user(request, db)
    feedback, remembered, past_answers = account_memory(user, db, all_contents)
    result = recommend(all_contents, [source], {"categories": [source.category]}, user.preferences if user else None, feedback, remembered, past_answers)
    rows = result.get(source.category, [])
    return {"source": content_dict(source), "results": [{"content": content_dict(x["content"]), "score": x["score"], "reason": x["reason"]} for x in rows]}

@app.post("/api/recommend", dependencies=[Depends(csrf)])
def recommendations(data: RecommendInput, request: Request, db: Session = Depends(get_db)):
    if len(set(data.source_ids)) != len(data.source_ids): raise HTTPException(422, "Tekrarlı kaynak")
    sources = db.scalars(select(Content).where(Content.id.in_(data.source_ids), Content.category.in_(CATEGORIES))).all()
    if len(sources) != len(data.source_ids): raise HTTPException(422, "İçerik bulunamadı")
    all_contents = db.scalars(select(Content).where(Content.category.in_(CATEGORIES))).all()
    allowed = set().union(*(set(x.themes + x.moods + x.genres) for x in sources))
    if not set(data.answers.features) <= allowed: raise HTTPException(422, "Seçilen özellik kaynak içeriklerde yok")
    user = optional_user(request, db)
    feedback, remembered, past_answers = account_memory(user, db, all_contents)
    result = recommend(all_contents, sources, data.answers.model_dump(), user.preferences if user else None, feedback, remembered, past_answers)
    output = {category: [{"content": content_dict(x["content"]), "score": x["score"], "reason": x["reason"]} for x in rows] for category, rows in result.items()}
    if user:
        db.add(RecommendationRun(user_id=user.id, request_data=data.model_dump(), results=output)); db.commit()
    return output

class TopicInput(BaseModel):
    query: str = Field(default="", max_length=300)
    excluded_topics: list[str] = Field(default_factory=list, max_length=5)
    match: str = "all"
    limit: int = Field(default=8, ge=1, le=24)
    source_ids: list[int] = Field(default_factory=list, max_length=5)
    topics: list[str] = Field(default_factory=list, max_length=5)
    categories: list[str] = Field(default_factory=lambda: list(CATEGORIES))


@app.get("/api/topics")
def available_topics(db: Session = Depends(get_db)):
    items = db.scalars(select(Content).where(Content.category.in_(CATEGORIES))).all()
    return [{"name": topic, "count": sum(topic in (item.topics or []) for item in items),
             "categories": {category: sum(topic in (item.topics or []) and item.category == category for item in items) for category in CATEGORIES}}
            for topic in TOPICS]


@app.get("/api/topics/resolve")
def resolve_topics(q: str = Query(default="", max_length=300)):
    return resolve_query(q)


@app.post("/api/topics/recommend", dependencies=[Depends(csrf)])
def topic_recommendations(data: TopicInput, request: Request, db: Session = Depends(get_db)):
    if not data.categories or not set(data.categories) <= set(CATEGORIES):
        raise HTTPException(422, "Geçersiz kategori")
    parsed = resolve_query(data.query)
    topics = sorted(set(data.topics) | set(parsed['topics']))
    excluded = sorted(set(data.excluded_topics) | set(parsed['excluded_topics']))
    if data.match not in {"all", "any"}:
        raise HTTPException(422, "Geçersiz konu eşleştirme modu")
    if len(topics) > 5 or len(excluded) > 5:
        raise HTTPException(422, "En fazla 5 konu seçebilir veya dışlayabilirsin")
    if set(topics) & set(excluded):
        raise HTTPException(422, "Aynı konu hem istenen hem dışlanan olamaz")
    if data.query.strip() and not parsed['topics'] and not parsed['excluded_topics']:
        raise HTTPException(422, "İsteğinde tanınan konu yok. Konu listesinden seçim yapabilirsin")
    if not (set(topics) | set(excluded)) <= set(TOPICS):
        raise HTTPException(422, "Geçersiz konu")
    if not data.source_ids and not topics:
        raise HTTPException(422, "Bir konu veya kaynak eser seçmelisiniz")
    if len(set(data.source_ids)) != len(data.source_ids):
        raise HTTPException(422, "Tekrarlı kaynak")
    items = db.scalars(select(Content).where(Content.category.in_(CATEGORIES))).all()
    sources = [item for item in items if item.id in data.source_ids]
    if len(sources) != len(data.source_ids):
        raise HTTPException(422, "İçerik bulunamadı")
    user = optional_user(request, db)
    feedback, _, _ = account_memory(user, db, items)
    groups = topic_recommend(items, sources, topics, data.categories, feedback, excluded, data.match, data.limit)
    return {category: [{**row, "content": content_dict(row["content"])} for row in rows] for category, rows in groups.items()}


@app.put("/api/me/contents/{content_id}/{kind}", dependencies=[Depends(csrf)])
def interaction(content_id: int, kind: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if kind not in {"favorite", "like", "dislike"}: raise HTTPException(422, "Geçersiz işlem")
    item = db.get(Content, content_id)
    if not item or item.category not in CATEGORIES: raise HTTPException(404, "İçerik bulunamadı")
    if kind in {"like", "dislike"}:
        db.execute(delete(Interaction).where(Interaction.user_id == user.id, Interaction.content_id == content_id, Interaction.kind.in_(["like", "dislike"])))
    existing = db.scalar(select(Interaction).where(Interaction.user_id == user.id, Interaction.content_id == content_id, Interaction.kind == kind))
    if not existing: db.add(Interaction(user_id=user.id, content_id=content_id, kind=kind))
    db.commit(); return {"ok": True}

@app.delete("/api/me/contents/{content_id}/{kind}", dependencies=[Depends(csrf)])
def remove_interaction(content_id: int, kind: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if kind not in {"favorite", "like", "dislike"}: raise HTTPException(422, "Geçersiz işlem")
    db.execute(delete(Interaction).where(Interaction.user_id == user.id, Interaction.content_id == content_id, Interaction.kind == kind)); db.commit()
    return {"ok": True}

def history_source_names(run, db):
    ids = run.request_data.get("source_ids", [])
    lookup = {item.id: item for item in db.scalars(select(Content).where(Content.id.in_(ids))).all()}
    return [{"id": item_id, "title": lookup[item_id].title if item_id in lookup else "Katalogdan kaldırılan eser"} for item_id in ids]

@app.get("/api/me/history")
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    runs = db.scalars(select(RecommendationRun).where(RecommendationRun.user_id == user.id)
                      .order_by(RecommendationRun.created_at.desc(), RecommendationRun.id.desc()).limit(20)).all()
    return [{"id": run.id, "created_at": run.created_at, "request": run.request_data,
             "sources": history_source_names(run, db), "count": sum(len(rows) for rows in run.results.values())}
            for run in runs]

@app.get("/api/me/history/{run_id}")
def history_detail(run_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    run = db.scalar(select(RecommendationRun).where(RecommendationRun.id == run_id, RecommendationRun.user_id == user.id))
    if not run: raise HTTPException(404, "Geçmiş kaydı bulunamadı")
    ids = {row if isinstance(row, int) else row["content"]["id"] for rows in run.results.values() for row in rows}
    ids.update(run.request_data.get("source_ids", []))
    lookup = {item.id: item for item in db.scalars(select(Content).where(Content.id.in_(ids), Content.category.in_(CATEGORIES))).all()}
    results = {}
    missing = 0
    legacy = False
    for category, rows in run.results.items():
        if category not in CATEGORIES: continue
        results[category] = []
        for row in rows:
            item_id = row if isinstance(row, int) else row["content"]["id"]
            if item_id not in lookup: missing += 1; continue
            legacy = legacy or isinstance(row, int)
            results[category].append({"content": content_dict(lookup[item_id]),
                                     "score": None if isinstance(row, int) else row.get("score"),
                                     "reason": "Eski öneri kaydı; gerekçe saklanmamış." if isinstance(row, int) else row.get("reason", "")})
    return {"id": run.id, "created_at": run.created_at, "request": run.request_data,
            "sources": [content_dict(lookup[item_id]) for item_id in run.request_data.get("source_ids", []) if item_id in lookup],
            "results": results, "missing_count": missing, "legacy": legacy}


_static_env = os.getenv("STATIC_DIR")
_static_dir = Path(_static_env) if _static_env else Path(__file__).resolve().parents[2] / "frontend" / "dist"
if (_static_dir / "index.html").is_file():
    if (_static_dir / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=_static_dir / "assets"), name="assets")
    if (_static_dir / "art").is_dir():
        app.mount("/art", StaticFiles(directory=_static_dir / "art"), name="art")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/") or full_path == "api":
            raise HTTPException(404, "Bulunamadı")
        candidate = (_static_dir / full_path).resolve()
        if full_path and candidate.is_file() and _static_dir.resolve() in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(_static_dir / "index.html")
