"""catalog_details.apply_details: manifest'te acikca null olan trailer_url temizlenir."""
import json

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.catalog_details import apply_details
from app.models import Base, Content


def _build_db(trailer_url):
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    db = session_factory()
    db.add(
        Content(
            category="dizi",
            title="Ornek Dizi",
            description="Aciklama",
            source="local",
            source_id="ornek-dizi",
            year=2001,
            creators=["Yazar"],
            trailer_url=trailer_url,
        )
    )
    db.commit()
    return db


def _manifest(tmp_path, trailer_url):
    payload = {
        "items": [
            {
                "category": "dizi",
                "title": "Ornek Dizi",
                "year": 2001,
                "creators": ["Yazar"],
                "metadata_source_url": "https://example.com/ornek-dizi",
                "trailer_url": trailer_url,
            }
        ]
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_manifest_null_clears_existing_trailer_url(tmp_path):
    db = _build_db("https://www.youtube.com/watch?v=cKWBjDnbCPY")
    apply_details(db, _manifest(tmp_path, None))
    row = db.scalars(select(Content)).one()
    assert row.trailer_url is None


def test_manifest_url_fills_empty_trailer_url(tmp_path):
    db = _build_db(None)
    apply_details(db, _manifest(tmp_path, "https://www.youtube.com/watch?v=_Cqq9rAEync"))
    row = db.scalars(select(Content)).one()
    assert row.trailer_url == "https://www.youtube.com/watch?v=_Cqq9rAEync"
