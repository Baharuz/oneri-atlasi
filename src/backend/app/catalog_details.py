"""Source-backed catalog enrichment. Dry-run by default; no guessed metadata."""
import argparse
import datetime
import json
from pathlib import Path
from sqlalchemy import select
from .models import Content

DEFAULT_MANIFEST = Path(__file__).resolve().parents[1] / "data" / "catalog-details.json"
DATE_FIELDS = ("imdb_rating_captured_on", "first_air_date", "last_air_date")
INT_FIELDS = ("season_count", "episode_count")
TEXT_FIELDS = ("imdb_rating_source", "runtime_status", "episodes_source_url", "trailer_url")


def _parse_date(value):
    if value is None:
        return None
    if isinstance(value, datetime.date):
        return value
    return datetime.date.fromisoformat(value)


def _is_https(value):
    return isinstance(value, str) and value.startswith("https://")


def apply_details(db, manifest=DEFAULT_MANIFEST, overwrite=False):
    payload = json.loads(Path(manifest).read_text(encoding="utf-8"))
    lookup = {(item.category, item.title): item for item in db.scalars(select(Content)).all()}
    records = []
    seen = set()
    for row in payload["items"]:
        key = (row["category"], row["title"])
        if key in seen or key not in lookup:
            raise ValueError("Tekrarlı veya katalogda bulunmayan eser: " + repr(key))
        seen.add(key)
        if type(row["year"]) is not int or not 1 <= row["year"] <= 2100:
            raise ValueError("Geçersiz yıl")
        if not row["creators"] or not all(isinstance(name, str) and name.strip() for name in row["creators"]):
            raise ValueError("Geçersiz eser sahibi")
        if not _is_https(row["metadata_source_url"]):
            raise ValueError("HTTPS kaynak gerekli")
        if row.get("imdb_rating") is not None:
            rating = row["imdb_rating"]
            if isinstance(rating, bool) or not isinstance(rating, (int, float)) or not 0 <= rating <= 10:
                raise ValueError("Geçersiz IMDb puanı")
            if not _is_https(row.get("imdb_rating_source")):
                raise ValueError("IMDb puanı için HTTPS kaynak gerekli")
            _parse_date(row.get("imdb_rating_captured_on"))
        for field in DATE_FIELDS:
            if row.get(field) is not None:
                _parse_date(row[field])
        for field in ("imdb_rating_source", "episodes_source_url", "trailer_url", "image_url", "image_source_url"):
            if row.get(field) is not None and not _is_https(row[field]):
                raise ValueError(f"{field} HTTPS olmalı")
        if row.get("image_url") is not None:
            if not (row.get("image_credit") or "").strip():
                raise ValueError("image_url varsa image_credit gerekli")
            if not _is_https(row.get("image_source_url")):
                raise ValueError("image_url varsa image_source_url HTTPS olmalı")
        for field in INT_FIELDS:
            if row.get(field) is not None and (type(row[field]) is not int or row[field] <= 0):
                raise ValueError(f"{field} pozitif tam sayı olmalı")
        if row.get("external_links") is not None:
            for link in row["external_links"]:
                if not isinstance(link, dict) or not (link.get("label") or "").strip() or not _is_https(link.get("url")):
                    raise ValueError("Geçersiz external_links kaydı")
        records.append((lookup[key], row))

    for item, row in records:
        # Preserve manual edits unless an explicit import asks to overwrite.
        if overwrite or (item.year is None and not item.creators):
            item.year = row["year"]
            item.creators = row["creators"]
            item.metadata_source_url = row["metadata_source_url"]
        if row.get("imdb_rating") is not None and (overwrite or item.imdb_rating is None):
            item.imdb_rating = float(row["imdb_rating"])
            item.imdb_rating_source = row["imdb_rating_source"]
            item.imdb_rating_captured_on = _parse_date(row["imdb_rating_captured_on"])
        for field in ("first_air_date", "last_air_date"):
            if row.get(field) is not None and (overwrite or getattr(item, field) is None):
                setattr(item, field, _parse_date(row[field]))
        for field in INT_FIELDS:
            if row.get(field) is not None and (overwrite or getattr(item, field) is None):
                setattr(item, field, row[field])
        for field in ("runtime_status", "episodes_source_url", "trailer_url"):
            if row.get(field) is not None and (overwrite or getattr(item, field) is None):
                setattr(item, field, row[field])
        # Manifest'te alan açıkça null ise değer temizlenir: "fragman yok" durumu
        # böyle ifade edilir; aksi halde eski (bozuk) URL katalogda kalırdı.
        if "trailer_url" in row and row["trailer_url"] is None and item.trailer_url is not None:
            item.trailer_url = None
        if row.get("main_cast") and (overwrite or not item.main_cast):
            item.main_cast = row["main_cast"]
        if row.get("external_links") and (overwrite or not item.external_links):
            item.external_links = row["external_links"]
        if row.get("image_url") and (overwrite or not item.image_url or item.image_url.startswith("/art/")):
            item.image_url = row["image_url"]
            item.image_credit = row["image_credit"]
            item.image_source_url = row["image_source_url"]
    db.flush()


def coverage(db):
    rows = db.scalars(select(Content)).all()
    return {
        "total": len(rows),
        "with_year": sum(item.year is not None for item in rows),
        "with_creators": sum(bool(item.creators) for item in rows),
        "with_imdb": sum(item.imdb_rating is not None for item in rows),
        "with_trailer": sum(bool(item.trailer_url) for item in rows),
        "with_cast": sum(bool(item.main_cast) for item in rows),
        "with_seasons": sum(item.season_count is not None for item in rows),
        "with_real_cover": sum(bool(item.image_url and item.image_url.startswith("https://")) for item in rows),
        "missing": [{"category": item.category, "title": item.title} for item in rows if item.year is None or not item.creators],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", nargs="?", default=str(DEFAULT_MANIFEST))
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    from .db import SessionLocal
    with SessionLocal() as db:
        apply_details(db, args.manifest, args.overwrite)
        print(json.dumps(coverage(db), ensure_ascii=False, indent=2))
        if args.apply:
            db.commit()
        else:
            db.rollback()


if __name__ == "__main__":
    main()
