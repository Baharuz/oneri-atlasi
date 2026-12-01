#!/usr/bin/env python
"""Film/dizi fragman sorun envanteri ve Turkiye alternatifi arama araci.

Salt okunur: katalog URL'lerini veya DB'yi degistirmez. Girdi olarak mevcut
fragman denetim CSV'sini kullanir; film/dizi disindaki kategorileri atlar.

Envanter gruplari:
  a) unavailable / geo / age  -> mevcut URL bu baglamda kullanilamiyor
  b) blocked                  -> YouTube bot/429 nedeniyle yeniden teyit gerekli
  c) trailer yok              -> trailer_url bos

Aday arama (istege bagli): yt-dlp ile YouTube aramasi yapar, adaylari
Türkçe dil ipucu + resmi kanal tahmini + embed/ulke dogrulamasi ile puanlar.
Istemci indirme yapmaz; yalnizca oynatilabilirlik metadatasi okur.

Kullanim:
  python docs/tools/find_tr_trailers.py --inventory-only
  python docs/tools/find_tr_trailers.py --limit 8 --workers 2
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_trailers import check, parse_id  # noqa: E402

PROBLEM_STATUSES = {"unavailable", "geo", "age"}
REVIEW_STATUSES = {"blocked"}

TR_HINTS = re.compile(r"t[üu]rk[çc]e|turkish|dublaj|altyaz[ıi]|altyazili|t[üu]rk[çc]e altyaz", re.IGNORECASE)
NEGATIVE = re.compile(
    r"reaction|parody|fan ?made|concept|minecraft|gta|hindi|tamil|telugu|espa[nñ]ol|portugu[eê]s|"
    r"fran[cç]ais|deutsch|italiano|русск|кино|full movie|movie clip|scene|behind the scenes|interview|"
    r"\bbts\b|[çc]eviri|lyrics|lyric video|\bklip\b|karaoke|remix|slowed|nightcore|parodi|parody",
    re.IGNORECASE,
)
# Baslikta gecmesine izin verilen, eser kimligini degistirmeyen kelimeler.
ALLOW_EXTRA = re.compile(
    r"fragman|trailer|teaser|tan[iı]t[iı]m|altyaz|dublaj|t[uü]rk[çc]e|turkish|official|resmi|hd|4k|"
    r"1080p|subtitled|izle|sinema|film|movie|yeni|yayin|yayın|fragmani|fragmanı|sezon|bölüm|bolum",
    re.IGNORECASE,
)
STOPWORDS = {"the", "a", "an", "of", "and", "le", "la", "les", "der", "die", "das", "el", "los", "il"}
OFFICIAL_HINTS = re.compile(
    r"official|warner|universal|disney|sony|paramount|netflix|amazon|prime video|apple tv|hbo|max\b|"
    r"fx\b|bbc|syfy|showtime|amc|lionsgate|a24|studio|pictures|entertainment|film|sinema|da[ğg][ıi]t[ıi]m|"
    r"yap[ıi]m|distribüt|turkiye|türkiye",
    re.IGNORECASE,
)


def load_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def youtube_search(query: str, limit: int = 6, timeout: int = 40) -> list[dict]:
    command = [
        sys.executable,
        "-m",
        "yt_dlp",
        "--flat-playlist",
        "--dump-single-json",
        "--no-warnings",
        "--socket-timeout",
        "15",
        f"ytsearch{limit}:{query}",
    ]
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return []
    if proc.returncode != 0 or not proc.stdout.strip():
        return []
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return []
    return data.get("entries") or []


def candidate_score(entry: dict) -> dict:
    title = entry.get("title") or ""
    channel = entry.get("channel") or entry.get("uploader") or ""
    duration = entry.get("duration") or 0
    text = f"{title} {channel}"
    return {
        "video_id": entry.get("id"),
        "candidate_title": title,
        "channel": channel,
        "duration": duration,
        "channel_url": entry.get("channel_url") or entry.get("uploader_url"),
        "tr_language": bool(TR_HINTS.search(text)),
        "official_guess": bool(OFFICIAL_HINTS.search(channel)),
        "noise": bool(NEGATIVE.search(title)),
    }


def norm_tokens(text: str) -> list[str]:
    text = (text or "").lower()
    for source, target in (
        ("ı", "i"),
        ("ş", "s"),
        ("ğ", "g"),
        ("ç", "c"),
        ("ö", "o"),
        ("ü", "u"),
        ("â", "a"),
        ("î", "i"),
    ):
        text = text.replace(source, target)
    return re.findall(r"[a-z0-9]+", text)


def relevance(candidate_title: str, work_title: str) -> dict:
    """Aday basliginin eserle ayni yapim oldugunu kabaca dogrular.

    `seri_riski`: aday baslikta eser adinda olmayan anlamli kelime var
    (or. "Alien" -> "Alien: Romulus"). Filtre degil, insan teyidi isareti;
    boyle adaylar listede sona atilir.
    """
    work = [token for token in norm_tokens(work_title) if token not in STOPWORDS]
    cand = norm_tokens(candidate_title)
    if not work:
        return {"covers_work": True, "seri_riski": False, "ek_kelimeler": ""}
    covers = all(token in cand for token in work)
    work_set = set(work)
    extra = [
        token
        for token in cand
        if token not in work_set
        and token not in STOPWORDS
        and len(token) > 2
        and not token.isdigit()
        and not ALLOW_EXTRA.search(token)
    ]
    return {"covers_work": covers, "seri_riski": bool(extra), "ek_kelimeler": " ".join(sorted(set(extra))[:6])}


def check_verified(video_id: str, attempts: int = 3, base_sleep: float = 12.0) -> dict:
    """check() sonucu bot/429 ise artan bekleme ile yeniden dener."""
    verdict = check(video_id, timeout=45)
    for attempt in range(1, attempts):
        if verdict.get("status") not in {"blocked", "rate_limit", "unknown"}:
            break
        time.sleep(base_sleep * attempt)
        verdict = check(video_id, timeout=45)
    return verdict


def _cell(text: object) -> str:
    """Markdown tablo hucresi: boru karakteri ve fazla bosluk temizlenir."""
    cleaned = " ".join(str("" if text is None else text).replace("|", "/").split())
    return cleaned or "-"


def _recommendation(verdict: dict, candidate: dict) -> str:
    """Dogrulama sonucunu insan icin okunur bir oneriye cevirir."""
    status = verdict.get("status")
    if status == "ok":
        if candidate["tr_language"]:
            return "tr_aday"
        if candidate["official_guess"]:
            return "resmi_orijinal_aday"
        return "embed_uygun_dil_belirsiz"
    if status in {"blocked", "rate_limit", "unknown"}:
        return "dogrulanamadi"
    return "oynatilamiyor"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", default="docs/audits/trailer-audit-2026-12-02.csv")
    parser.add_argument("--out", default="docs/audits/trailer-tr-alternatives-2026-12-02")
    parser.add_argument("--limit", type=int, default=0, help="Aday aramasi yapilacak eser sayisi (0 = yalniz envanter)")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--sleep", type=float, default=0.8, help="Aramalar arasi bekleme (sn)")
    parser.add_argument("--inventory-only", action="store_true")
    args = parser.parse_args()

    rows = load_rows(Path(args.audit))
    items = [row for row in rows if (row.get("category") or "").lower() in {"film", "dizi"}]

    groups = {
        "mevcut_url_kullanilamiyor": [row for row in items if row["status"] in PROBLEM_STATUSES],
        "yeniden_teyit_gerekli": [row for row in items if row["status"] in REVIEW_STATUSES],
        "trailer_yok": [row for row in items if not (row.get("trailer_url") or "").strip()],
    }
    if not groups["trailer_yok"]:
        # CSV'de URL bos olanlar status=no_id olarak gelir.
        groups["trailer_yok"] = [row for row in items if row["status"] == "no_id"]

    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)

    inventory_path = output.with_name(output.name + "-inventory.csv")
    with inventory_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["grup", "content_id", "title", "category", "status", "video_id", "trailer_url"])
        for group, group_rows in groups.items():
            for row in group_rows:
                writer.writerow(
                    [
                        group,
                        row.get("content_id"),
                        row.get("title"),
                        row.get("category"),
                        row.get("status"),
                        row.get("video_id"),
                        row.get("trailer_url"),
                    ]
                )

    pending = groups["mevcut_url_kullanilamiyor"] + groups["yeniden_teyit_gerekli"]
    todo = pending[: args.limit] if args.limit else []

    candidate_rows: list[dict] = []
    if todo and not args.inventory_only:
        for index, row in enumerate(todo, start=1):
            title = row.get("title") or ""
            current_id = row.get("video_id") or ""
            queries = [f"{title} Türkçe fragman", f"{title} fragman"]
            seen: set[str] = set()
            found: list[dict] = []
            for query in queries:
                for entry in youtube_search(query):
                    scored = candidate_score(entry)
                    video_id = scored["video_id"]
                    if not video_id or video_id in seen or video_id == current_id:
                        continue
                    if scored["noise"]:
                        continue
                    if not (30 <= (scored.get("duration") or 0) <= 900):
                        continue
                    rel = relevance(scored["candidate_title"], title)
                    if not rel["covers_work"]:
                        continue
                    seen.add(video_id)
                    found.append({**scored, "query": query, **rel})
                time.sleep(args.sleep)
            found.sort(
                key=lambda value: (
                    not value["seri_riski"],
                    value["tr_language"],
                    value["official_guess"],
                ),
                reverse=True,
            )
            for rank, candidate in enumerate(found[:3], start=1):
                verdict = check_verified(candidate["video_id"])
                candidate_rows.append(
                    {
                        "content_id": row.get("content_id"),
                        "title": title,
                        "category": row.get("category"),
                        "current_url": row.get("trailer_url"),
                        "current_status": row.get("status"),
                        "query": candidate["query"],
                        "rank": rank,
                        "video_id": candidate["video_id"],
                        "candidate_title": candidate["candidate_title"],
                        "channel": candidate["channel"],
                        "channel_url": candidate.get("channel_url"),
                        "duration": candidate["duration"],
                        "tr_language": candidate["tr_language"],
                        "official_guess": candidate["official_guess"],
                        "seri_riski": candidate["seri_riski"],
                        "ek_kelimeler": candidate["ek_kelimeler"],
                        "playable_in_embed": verdict.get("playable_in_embed"),
                        "availability": verdict.get("availability"),
                        "status": verdict.get("status"),
                        "evidence": verdict.get("evidence"),
                        "verified_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "recommendation": _recommendation(verdict, candidate),
                    }
                )
                time.sleep(args.sleep)
            print(f"  {index}/{len(todo)} {title}: aday={len(found)}", flush=True)

    columns = [
        "content_id",
        "title",
        "category",
        "current_url",
        "current_status",
        "query",
        "rank",
        "video_id",
        "candidate_title",
        "channel",
        "channel_url",
        "duration",
        "tr_language",
        "official_guess",
        "seri_riski",
        "ek_kelimeler",
        "playable_in_embed",
        "availability",
        "status",
        "evidence",
        "verified_at",
        "recommendation",
    ]
    candidates_path = output.with_name(output.name + "-candidates.csv")
    with candidates_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(candidate_rows)

    def group_name(status: str) -> str:
        return {
            "unavailable": "mevcut_url_kullanilamiyor",
            "geo": "mevcut_url_kullanilamiyor",
            "age": "mevcut_url_kullanilamiyor",
            "blocked": "yeniden_teyit_gerekli",
            "no_id": "trailer_yok",
        }.get(status, "diger")

    lines = [
        "# Film/dizi fragman sorun envanteri ve Turkiye alternatifleri",
        "",
        f"- Tarih: {datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')}",
        "- Kapsam: yalnizca film ve dizi (kitap/oyun haric).",
        f"- Kaynak: `{args.audit}`",
        "",
        "## Envanter",
        "",
        "| Grup | Adet |",
        "| --- | --- |",
        f"| Bu URL ile oynatilamiyor (unavailable/geo/age) | {len(groups['mevcut_url_kullanilamiyor'])} |",
        f"| Yeniden teyit gerekli (blocked - bot/429) | {len(groups['yeniden_teyit_gerekli'])} |",
        f"| Fragman yok | {len(groups['trailer_yok'])} |",
        "",
        "`unavailable` YouTube'un genel \"not available\" yanitidir; silinme kaniti degildir.",
        "",
        "## Ilk Tur Aday Sonuclari",
        "",
        f"- Aday aranan eser: {len(todo)} / {len(pending)}",
        f"- Uretilen aday satiri: {len(candidate_rows)}",
        f"- Onaylanan (embed+ulke): {sum(1 for row in candidate_rows if row['status'] == 'ok')}",
        f"- Dogrulanamayan (bot/429): {sum(1 for row in candidate_rows if row['recommendation'] == 'dogrulanamadi')}",
        "",
    ]
    if candidate_rows:
        lines += [
            "| Eser | Aday | Kanal | TR dil | Embed | Durum | Oneri | Not |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for row in candidate_rows[:60]:
            if row["recommendation"] == "oynatilamiyor":
                continue
            risk = _cell("ek kelime (yerel ad/seri olabilir)" if row["seri_riski"] else "")
            lines.append(
                f"| {_cell(row['title'])[:45]} | {_cell(row['candidate_title'])[:55]} | "
                f"{_cell(row['channel'])[:35]} | "
                f"{'evet' if row['tr_language'] else 'hayir'} | {row['playable_in_embed']} | "
                f"{row['status']} | {row['recommendation']} | {risk} |"
            )
    lines += [
        "",
        "## Yontem ve Sinirlar",
        "",
        "- Adaylar YouTube aramasindan gelir; `tr_language` baslik/kanalda Turkce/dublaj/altyazi ipucuna bakar.",
        "- `official_guess` yalnizca kanal adi sezgisidir (studio/dagitimci/yayinci); insan teyidi gerekir.",
        "- Eser adini icermeyen adaylar elenir; `seri_riski` = aday baslikta eser adi disinda anlamli kelime var (yerel ad, alt baslik veya ayni serinin baska filmi). Or. Alien aramasinin ilk iki sonucu Alien: Romulus (2024) idi, bu yuzden isaretlenir ve insan teyidi ister.",
        "- Her aday, mevcut audit ile ayni yontemle (yt-dlp + playable_in_embed) TR IP'sinden dogrulanir.",
        "- YouTube bot/429 verirse aday 3 kez artan beklemeyle yeniden denenir; hala engelliyse `dogrulanamadi` yazilir (bozuk denmez).",
        "- Indirme/kopyalama yapilmaz; yalnizca oynatilabilirlik metadatasi okunur.",
        "- Kalan eserler bir sonraki kisa turda ayni komutla `--limit` artirilarak islenebilir.",
        "",
    ]
    md_path = output.with_suffix(".md")
    md_path.write_text("\n".join(lines), encoding="utf-8")

    print(
        json.dumps(
            {
                "envanter": {group: len(group_rows) for group, group_rows in groups.items()},
                "aday_eser": len(todo),
                "aday_satiri": len(candidate_rows),
                "inventory_csv": str(inventory_path),
                "candidates_csv": str(candidates_path),
                "md": str(md_path),
            },
            ensure_ascii=False,
            indent=1,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
