import pytest
from datetime import date
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.catalog_update import ManifestError, apply_manifest
from app.db import Base
from app.main import content_dict
from app.models import Content, ContentTag, Interaction, Tag, User

SEED = (("kitap", "Bir Kitap"), ("film", "Bir Film"), ("oyun", "Bir Oyun"))

def _item(kind, number, **overrides):
    item = {"source": "local", "source_id": f"{kind}-{number}", "category": kind,
            "image_url": "https://images.example.com/kapak.jpg",
            "description": f"{kind} için elle yazılmış özgün bir tanıtım metni.",
            "image_source_url": "https://kaynak.example.com/eser",
            "image_credit": "Örnek Atıf"}
    item.update(overrides)
    return item

def _details(**overrides):
    item = {"creators": ["Bir Yaratıcı", "İkinci Yaratıcı"],
            "first_air_date": "2015-01-16", "last_air_date": "2018-07-06",
            "season_count": 2, "episode_count": 2, "runtime_status": "final",
            "main_cast": ["Oyuncu Bir", "Oyuncu İki"],
            "imdb_rating": 7.7,
            "imdb_rating_source": "https://www.imdb.com/title/tt3148266/",
            "imdb_rating_captured_on": "2026-12-01",
            "episodes_source_url": "https://api.tvmaze.com/shows/614/episodes",
            "trailer_url": "https://www.youtube.com/watch?v=fGGtWE12w8s",
            "external_links": [{"label": "Beyazperde · Orijinal Fragman", "url": "https://www.beyazperde.com/diziler/dizi-16835/video-19535909/"},
                               {"label": "JustWatch Türkiye", "url": "https://www.justwatch.com/tr/tv-sovu/12-maymun"}],
            "episodes": [{"season": 1, "number": 1, "title": "Pilot", "airdate": "2015-01-16"},
                         {"season": 2, "number": 1, "title": "Final", "airdate": "2018-07-06"}]}
    item.update(overrides)
    return item

@pytest.fixture()
def session():
    engine = create_engine("sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine)() as db:
        for index, (category, title) in enumerate(SEED):
            db.add(Content(category=category, title=title, description=f"{title}: dostluk temalarını sıcak bir atmosferle buluşturan bir {category}.", genres=[], themes=["dostluk"], moods=["sıcak"], source="local", source_id=f"{category}-{index+1}"))
        db.commit()
        yield db
        db.rollback()

def test_apply_updates_and_preserves_relations(session):
    record = session.scalar(select(Content).where(Content.source_id == "kitap-1"))
    identity = (record.id, record.source, record.source_id)
    user = User(email="manifest@example.com", password_hash="x")
    tag = Tag(kind="theme", name="dostluk")
    session.add_all([user, tag])
    session.commit()
    session.add_all([Interaction(user_id=user.id, content_id=record.id, kind="favorite"), ContentTag(content_id=record.id, tag_id=tag.id)])
    session.commit()

    plan = apply_manifest(session, [_item("kitap", 1), _item("film", 2)])

    assert len(plan) == 2 and "image_url" in plan[0]["changes"]
    session.expire_all()
    updated = session.scalar(select(Content).where(Content.source_id == "kitap-1"))
    assert (updated.id, updated.source, updated.source_id) == identity
    assert updated.image_url == "https://images.example.com/kapak.jpg"
    assert "atmosferle buluşturan" not in updated.description
    assert session.scalar(select(Interaction).where(Interaction.content_id == identity[0], Interaction.kind == "favorite")) is not None
    assert session.scalar(select(ContentTag).where(ContentTag.content_id == identity[0])) is not None
    payload = content_dict(updated)
    assert payload["image_source_url"] == "https://kaynak.example.com/eser"
    assert payload["image_credit"] == "Örnek Atıf"
    assert payload["description"] == "kitap için elle yazılmış özgün bir tanıtım metni."

def test_second_apply_is_idempotent(session):
    items = [_item("kitap", 1), _item("film", 2)]
    assert apply_manifest(session, items)
    snapshot = [(r.source_id, r.image_url, r.description, r.image_credit) for r in session.scalars(select(Content).order_by(Content.id))]
    assert apply_manifest(session, items) == []
    session.expire_all()
    assert snapshot == [(r.source_id, r.image_url, r.description, r.image_credit) for r in session.scalars(select(Content).order_by(Content.id))]

def test_dry_run_previews_without_writing(session):
    plan = apply_manifest(session, [_item("kitap", 1)], write=False)
    assert plan and plan[0]["changes"]["image_url"]["to"] == "https://images.example.com/kapak.jpg"
    session.expire_all()
    assert session.scalar(select(Content).where(Content.source_id == "kitap-1")).image_url is None

def test_validation_errors_block_all_writes(session):
    items = [_item("kitap", 1),
             _item("film", 2, image_url="http://example.com/a.jpg"),
             _item("kitap", 9),
             _item("kitap", 1),
             _item("oyun", 3, category="gecersiz"),
             _item("oyun", 3, description="Bir Oyun: dostluk temalarını sıcak bir atmosferle buluşturan bir oyun.")]
    with pytest.raises(ManifestError) as error:
        apply_manifest(session, items)
    assert len(error.value.errors) >= 5
    session.expire_all()
    assert all(r.image_url is None for r in session.scalars(select(Content)))
    assert all("atmosferle buluşturan" in r.description for r in session.scalars(select(Content)))

def test_write_failure_rolls_back_everything(session, monkeypatch):
    from app import catalog_update
    calls, real = {"count": 0}, catalog_update._set_fields
    def boom(record, item):
        calls["count"] += 1
        if calls["count"] == 2: raise RuntimeError("yazma hatası")
        real(record, item)
    monkeypatch.setattr(catalog_update, "_set_fields", boom)
    with pytest.raises(RuntimeError):
        catalog_update.apply_manifest(session, [_item("kitap", 1), _item("film", 2)])
    session.expire_all()
    assert all(r.image_url is None and r.image_credit is None for r in session.scalars(select(Content)))

def test_missing_or_blank_credit_blocks_entire_manifest(session):
    items = [_item("kitap", 1, image_credit="   "),
             _item("film", 2),
             _item("oyun", 3, image_credit=None)]
    with pytest.raises(ManifestError) as error:
        apply_manifest(session, items)
    assert any("image_credit" in message for message in error.value.errors)
    session.expire_all()
    assert all(r.image_url is None and r.image_credit is None and "atmosferle buluşturan" in r.description for r in session.scalars(select(Content)))

def test_manifest_applies_verified_details_idempotently(session):
    items = [_item("film", 2, **_details())]
    plan = apply_manifest(session, items)
    assert plan and plan[0]["changes"]["imdb_rating"] == {"from": None, "to": 7.7}
    assert plan[0]["changes"]["first_air_date"] == {"from": None, "to": "2015-01-16"}
    session.expire_all()
    updated = session.scalar(select(Content).where(Content.source_id == "film-2"))
    assert updated.imdb_rating == 7.7
    assert updated.imdb_rating_captured_on == date(2026, 12, 1)
    assert updated.imdb_rating_source == "https://www.imdb.com/title/tt3148266/"
    assert (updated.first_air_date, updated.last_air_date) == (date(2015, 1, 16), date(2018, 7, 6))
    assert (updated.season_count, updated.episode_count, updated.runtime_status) == (2, 2, "final")
    assert updated.main_cast == ["Oyuncu Bir", "Oyuncu İki"]
    assert [episode["title"] for episode in updated.episodes] == ["Pilot", "Final"]
    assert updated.creators == ["Bir Yaratıcı", "İkinci Yaratıcı"]
    assert updated.trailer_url == "https://www.youtube.com/watch?v=fGGtWE12w8s"
    assert [link["label"] for link in updated.external_links] == ["Beyazperde · Orijinal Fragman", "JustWatch Türkiye"]
    assert apply_manifest(session, items) == []
    assert apply_manifest(session, [_item("film", 2)]) == []
    session.expire_all()
    again = session.scalar(select(Content).where(Content.source_id == "film-2"))
    assert again.episodes and again.imdb_rating == 7.7 and again.description.startswith("film için")

@pytest.mark.parametrize("overrides,message", [
    ({"imdb_rating": 11}, "imdb_rating 0-10"),
    ({"imdb_rating_captured_on": None}, "imdb_rating_captured_on"),
    ({"imdb_rating_source": "http://www.imdb.com/title/tt3148266/"}, "HTTPS"),
    ({"first_air_date": "2015-13-01"}, "ISO tarih"),
    ({"last_air_date": "2014-01-16"}, "önce olamaz"),
    ({"episode_count": 3}, "uyuşmuyor"),
    ({"season_count": 3}, "sezon sayısıyla"),
    ({"episodes": [{"season": 1, "number": 1, "title": "Pilot", "airdate": "2015-01-16"},
                   {"season": 1, "number": 1, "title": "Tekrar", "airdate": "2015-01-23"}]}, "tekrarlı"),
    ({"main_cast": [""]}, "metin listesi"),
    ({"trailer_url": "http://www.youtube.com/watch?v=fGGtWE12w8s"}, "trailer_url"),
    ({"trailer_url": "https://example.com/watch?v=fGGtWE12w8s"}, "trailer_url"),
    ({"trailer_url": "https://www.youtube.com/watch"}, "trailer_url"),
    ({"external_links": [{"label": "JustWatch", "url": "http://www.justwatch.com/tr/tv-sovu/12-maymun"}]}, "HTTPS"),
    ({"external_links": [{"label": "  ", "url": "https://www.justwatch.com/tr/tv-sovu/12-maymun"}]}, "label"),
    ({"external_links": "https://www.justwatch.com/tr/tv-sovu/12-maymun"}, "liste"),
])
def test_manifest_rejects_invalid_verified_details(session, overrides, message):
    with pytest.raises(ManifestError) as error:
        apply_manifest(session, [_item("film", 2, **_details(**overrides))])
    assert any(message in item for item in error.value.errors)
    session.expire_all()
    record = session.scalar(select(Content).where(Content.source_id == "film-2"))
    assert record.imdb_rating is None and record.episodes == [] and record.first_air_date is None
