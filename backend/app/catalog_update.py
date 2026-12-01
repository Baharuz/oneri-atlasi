"""İnsan doğrulamalı manifest ile katalog kayıtlarını güvenli, idempotent güncelleyen CLI.

Kullanım:
    python -m app.catalog_update manifest.json          # dry-run önizleme
    python -m app.catalog_update manifest.json --apply  # tek transaction yazma

Manifest biçimi:
    {"items": [{"source": "...", "source_id": "...", "category": "kitap",
                "image_url": "https://...", "description": "...",
                "image_source_url": "https://...", "image_credit": "..."}]}

Yalnızca görsel/açıklama ve doğrulanmış ayrıntı alanları güncellenir; ID,
source/source_id, favoriler ve etiketler korunur. Boş (None) alanlar mevcut
DB değerini silmez.
"""
import argparse
import datetime
import json
from urllib.parse import urlparse

from sqlalchemy import select

from .models import Content

MVP_CATEGORIES = ("kitap", "film", "dizi", "oyun")
REQUIRED_FIELDS = ("source", "source_id", "category", "image_url", "description", "image_credit", "image_source_url")
DATE_FIELDS = ("imdb_rating_captured_on", "first_air_date", "last_air_date")
COUNT_FIELDS = ("season_count", "episode_count")
TEXT_DETAIL_FIELDS = ("runtime_status", "episodes_source_url", "imdb_rating_source", "trailer_url")
LIST_FIELDS = ("creators", "main_cast", "episodes", "external_links")
DETAIL_FIELDS = ("creators", *DATE_FIELDS, *COUNT_FIELDS, "runtime_status", "main_cast", "imdb_rating", "imdb_rating_source", "episodes", "episodes_source_url", "trailer_url", "external_links")
UPDATE_FIELDS = ("image_url", "description", "image_credit", "image_source_url", *DETAIL_FIELDS)

class ManifestError(ValueError):
    def __init__(self, errors):
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))

def load_manifest(path):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    items = data.get("items") if isinstance(data, dict) else data
    if not isinstance(items, list) or not items:
        raise ManifestError(["Manifest boş veya 'items' listesi değil."])
    return items

def _is_https(value):
    if not isinstance(value, str) or not value.strip(): return False
    parsed = urlparse(value.strip())
    return parsed.scheme == "https" and bool(parsed.netloc)

def _is_youtube_url(value):
    if not _is_https(value): return False
    parsed = urlparse(value.strip())
    host = (parsed.hostname or "").lower()
    if host in ("youtube.com", "www.youtube.com", "m.youtube.com"):
        query = dict(part.split("=", 1) for part in parsed.query.split("&") if "=" in part)
        return parsed.path == "/watch" and bool(query.get("v", "").strip())
    if host == "youtu.be":
        return len(parsed.path.strip("/")) >= 6 and "/" not in parsed.path.strip("/")
    return False

def _looks_generated(title, description):
    text = description or ""
    if " bir atmosferle buluşturan " in text: return True
    return text.startswith(f"{title}: ") and " temalarını " in text

def _parse_date(value):
    try:
        return datetime.date.fromisoformat(value)
    except (TypeError, ValueError):
        return None

def _is_positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0

def _jsonable(value):
    return value.isoformat() if isinstance(value, (datetime.date, datetime.datetime)) else value

def _validate_episodes(label, episodes, item, errors):
    if not isinstance(episodes, list):
        errors.append(f"{label}: episodes bir liste olmalı.")
        return
    seen, seasons = set(), set()
    for index, episode in enumerate(episodes, 1):
        if not isinstance(episode, dict):
            errors.append(f"{label}: episodes[{index}] bir nesne değil.")
            continue
        season, number, title, airdate = episode.get("season"), episode.get("number"), episode.get("title"), episode.get("airdate")
        if not _is_positive_int(season): errors.append(f"{label}: episodes[{index}] season pozitif tam sayı olmalı.")
        if not _is_positive_int(number): errors.append(f"{label}: episodes[{index}] number pozitif tam sayı olmalı.")
        if not isinstance(title, str) or not title.strip(): errors.append(f"{label}: episodes[{index}] bölüm başlığı boş olamaz.")
        if airdate is not None and _parse_date(airdate) is None: errors.append(f"{label}: episodes[{index}] airdate ISO tarih (YYYY-MM-DD) olmalı.")
        key = (season, number)
        if key in seen: errors.append(f"{label}: episodes içinde tekrarlı sezon/bölüm: {season}x{number}.")
        seen.add(key)
        if _is_positive_int(season): seasons.add(season)
    if item.get("episode_count") is not None and item["episode_count"] != len(episodes):
        errors.append(f"{label}: episode_count ({item['episode_count']}) bölüm listesiyle ({len(episodes)}) uyuşmuyor.")
    if item.get("season_count") is not None and seasons and item["season_count"] != len(seasons):
        errors.append(f"{label}: season_count ({item['season_count']}) bölüm listesindeki sezon sayısıyla ({len(seasons)}) uyuşmuyor.")

def _validate_external_links(label, links, errors):
    if not isinstance(links, list):
        errors.append(f"{label}: external_links bir liste olmalı.")
        return
    for index, link in enumerate(links, 1):
        if not isinstance(link, dict):
            errors.append(f"{label}: external_links[{index}] bir nesne değil.")
            continue
        if not isinstance(link.get("label"), str) or not link["label"].strip():
            errors.append(f"{label}: external_links[{index}] label boş olamaz.")
        if not _is_https(link.get("url")):
            errors.append(f"{label}: external_links[{index}] url HTTPS olmalı.")

def _validate_details(item, label, errors):
    for field in DATE_FIELDS:
        if item.get(field) is not None and _parse_date(item[field]) is None:
            errors.append(f"{label}: {field} ISO tarih (YYYY-MM-DD) olmalı.")
    for field in TEXT_DETAIL_FIELDS:
        if item.get(field) is not None and not isinstance(item[field], str):
            errors.append(f"{label}: {field} metin olmalı.")
    for field in ("imdb_rating_source", "episodes_source_url"):
        if item.get(field) and not _is_https(item[field]): errors.append(f"{label}: {field} HTTPS bir URL olmalı.")
    if item.get("trailer_url") and not _is_youtube_url(item["trailer_url"]):
        errors.append(f"{label}: trailer_url https://www.youtube.com/watch?v=... veya https://youtu.be/... biçiminde olmalı.")
    for field in COUNT_FIELDS:
        if item.get(field) is not None and not _is_positive_int(item[field]): errors.append(f"{label}: {field} pozitif tam sayı olmalı.")
    if item.get("runtime_status") is not None and not (item["runtime_status"] or "").strip(): errors.append(f"{label}: runtime_status boş olamaz.")
    if item.get("imdb_rating") is not None:
        rating = item["imdb_rating"]
        if isinstance(rating, bool) or not isinstance(rating, (int, float)) or not 0 <= rating <= 10: errors.append(f"{label}: imdb_rating 0-10 arası sayı olmalı.")
        if not _is_https(item.get("imdb_rating_source")): errors.append(f"{label}: imdb_rating varsa imdb_rating_source HTTPS olmalı.")
        if _parse_date(item.get("imdb_rating_captured_on")) is None: errors.append(f"{label}: imdb_rating varsa imdb_rating_captured_on ISO tarih olmalı.")
    for field in ("creators", "main_cast"):
        value = item.get(field)
        if value is not None and (not isinstance(value, list) or any(not isinstance(entry, str) or not entry.strip() for entry in value)):
            errors.append(f"{label}: {field} boş olmayan metin listesi olmalı.")
    if item.get("episodes") is not None: _validate_episodes(label, item["episodes"], item, errors)
    if item.get("external_links") is not None: _validate_external_links(label, item["external_links"], errors)
    first, last = _parse_date(item.get("first_air_date")), _parse_date(item.get("last_air_date"))
    if first and last and last < first: errors.append(f"{label}: last_air_date first_air_date'den önce olamaz.")

def find_record(db, item):
    return db.scalar(select(Content).where(Content.source == item.get("source"), Content.source_id == item.get("source_id")))

def validate_manifest(db, items):
    errors, seen = [], {}
    for index, item in enumerate(items):
        order = index + 1
        if not isinstance(item, dict):
            errors.append(f"#{order}: kayıt bir nesne değil.")
            continue
        label = f"{item.get('source')}/{item.get('source_id')}"
        empty = [name for name in REQUIRED_FIELDS if not isinstance(item.get(name), str) or not item[name].strip()]
        if empty: errors.append(f"{label}: zorunlu alanlar eksik veya boş: {', '.join(empty)}")
        if item.get("category") not in MVP_CATEGORIES: errors.append(f"{label}: geçersiz kategori: {item.get('category')!r} (izinli: {', '.join(MVP_CATEGORIES)}).")
        if item.get("image_url") and not _is_https(item["image_url"]): errors.append(f"{label}: image_url HTTPS bir URL olmalı.")
        if item.get("image_source_url") and not _is_https(item["image_source_url"]): errors.append(f"{label}: image_source_url HTTPS bir URL olmalı.")
        if item.get("image_credit") is not None and not isinstance(item["image_credit"], str): errors.append(f"{label}: image_credit metin olmalı.")
        if "description" in item and isinstance(item["description"], str) and not item["description"].strip(): errors.append(f"{label}: açıklama boş olamaz.")
        _validate_details(item, label, errors)
        key = (item.get("source"), item.get("source_id"))
        if key in seen: errors.append(f"{label}: tekrarlı anahtar (satır {seen[key]} ve {order}).")
        else: seen[key] = order
        record = find_record(db, item)
        if record is None:
            errors.append(f"{label}: katalogda eşleşen kayıt yok (source+source_id).")
            continue
        if record.category != item.get("category"): errors.append(f"{label}: kategori uyuşmuyor (katalog: {record.category}).")
        if _looks_generated(record.title, item.get("description")): errors.append(f"{label}: açıklama kalıp/otomatik metne benziyor.")
    return errors

def _normalize(field, value):
    if field in DATE_FIELDS and isinstance(value, str): return _parse_date(value)
    return value.strip() if isinstance(value, str) else value

def build_plan(db, items):
    plan = []
    for item in items:
        record = find_record(db, item)
        changes = {}
        for field in UPDATE_FIELDS:
            if field not in item: continue
            raw = item[field]
            if raw is None or raw == []: continue
            new = _normalize(field, raw)
            target = getattr(record, field)
            if target != new: changes[field] = {"from": _jsonable(target), "to": _jsonable(new)}
        if changes: plan.append({"id": record.id, "source": record.source, "source_id": record.source_id, "title": record.title, "changes": changes})
    return plan

def _set_fields(record, item):
    for field in UPDATE_FIELDS:
        if field not in item: continue
        if item[field] is None or item[field] == []: continue
        setattr(record, field, _normalize(field, item[field]))

def apply_manifest(db, items, write=True):
    """Doğrular; write=False ise yalnız plan döner. Hata halinde hiçbir değişiklik kalmaz."""
    errors = validate_manifest(db, items)
    if errors:
        db.rollback()
        raise ManifestError(errors)
    records = [(find_record(db, item), item) for item in items]
    plan = build_plan(db, items)
    if not write or not plan:
        db.rollback()
        return plan
    try:
        for record, item in records:
            _set_fields(record, item)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return plan

def main(argv=None):
    parser = argparse.ArgumentParser(description="Doğrulanmış katalog manifestini uygular (varsayılan dry-run).")
    parser.add_argument("manifest", help="JSON manifest dosyası")
    parser.add_argument("--apply", action="store_true", help="Değişiklikleri tek transaction içinde yazar.")
    args = parser.parse_args(argv)
    from .db import SessionLocal
    try:
        items = load_manifest(args.manifest)
        with SessionLocal() as db:
            plan = apply_manifest(db, items, write=args.apply)
    except ManifestError as error:
        print(json.dumps({"ok": False, "errors": error.errors}, ensure_ascii=False, indent=2))
        return 1
    except Exception as error:
        print(json.dumps({"ok": False, "error": str(error)}, ensure_ascii=False))
        return 1
    print(json.dumps({"ok": True, "mode": "apply" if args.apply else "dry-run", "changes": plan}, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
