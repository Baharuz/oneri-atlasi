#!/usr/bin/env python
"""Fragman (YouTube) erisilebilirlik denetimi - salt okunur.

Her benzersiz YouTube video ID'sini Turkiye IP'sinden yt-dlp ile sorgular;
yt-dlp'nin YouTube oynatici yanitindan okudugu `playable_in_embed`,
`availability`, yas siniri ve hata mesajlari kullanilir. Boylece
silinmis/ozel, bolge engeli, "baska sitelerde oynatma kapali" (embed yasagi),
yas/oturum ve ag/rate-limit durumlari ayrilir. Istenen formatlar cozuldugu
icin bolge engeli gerçek akis asamasinda yakalanir; embed durumu icin
YouTube'un playableInEmbed alani kanit kabul edilir. Yalnizca HTTP 200 veya
oEmbed basarisi "oynatiliyor" sayilmaz.

Kullanim:
  python docs/tools/audit_trailers.py --api http://127.0.0.1:8000/api/contents \
      --out docs/audits/trailer-audit-2026-12-02 --workers 4
  python docs/tools/audit_trailers.py --input items.json --limit 3
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

YOUTUBE_ID = re.compile(
    r"(?:v=|/embed/|youtu\.be/|/shorts/|/v/)([A-Za-z0-9_-]{11})"
)

STATUS_LABELS = {
    "ok": "Oynatilabiliyor (iframe/embed)",
    "geo": "Bolge engeli (Turkiye)",
    "embed_disabled": "Embedding yasak",
    "private": "Ozel video",
    "deleted": "Kaldirildi (acik kanit: removed/terminated)",
    "unavailable": "Erisilemez - sebep belirsiz (kaldirilmis/ozel/bolge olabilir)",
    "age": "Yas/oturum dogrulamasi",
    "rate_limit": "Ag/rate limit (belirsiz)",
    "blocked": "YouTube dogrulama/limit engeli (belirsiz)",
    "unknown": "Belirsiz",
    "no_id": "Gecerli YouTube ID yok",
    "not_checked": "Taranmadi",
}


def parse_id(url: str | None) -> str | None:
    if not url:
        return None
    match = YOUTUBE_ID.search(url)
    return match.group(1) if match else None


def load_items(api: str | None, path: str | None) -> list[dict]:
    if api:
        with urllib.request.urlopen(api, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
    else:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("items") or data.get("contents") or []
    return [item for item in data if isinstance(item, dict)]


def classify_error(text: str) -> str:
    lowered = text.lower()
    if (
        "available in your country" in lowered
        or "not available in your region" in lowered
        or "blocked it in your country" in lowered
        or "geo restriction" in lowered
    ):
        return "geo"
    if "playback on other websites has been disabled" in lowered or ("embed" in lowered and "disabled" in lowered):
        return "embed_disabled"
    if "private video" in lowered or "this video is private" in lowered or "video is private" in lowered:
        return "private"
    if (
        "has been removed" in lowered
        or "removed by the uploader" in lowered
        or "account associated with this video has been terminated" in lowered
        or "does not exist" in lowered
    ):
        return "deleted"
    if (
        "video is unavailable" in lowered
        or "video is not available" in lowered
        or "video unavailable" in lowered
        or "no longer available" in lowered
    ):
        # Genel "erişilemez" mesajı silinme kanıtı değildir: özel, bölge,
        # kaldırma veya yaş kısıtı olabilir; sebep belirsiz sayılır.
        return "unavailable"
    if "confirm your age" in lowered or "age-restricted" in lowered or "age restricted" in lowered:
        return "age"
    if "not a bot" in lowered or "pass cookies" in lowered or "cookies-to-yt-dlp" in lowered:
        return "blocked"
    if "429" in lowered or "too many requests" in lowered or "timed out" in lowered:
        return "rate_limit"
    return "unknown"


def check(video_id: str, timeout: int) -> dict:
    url = f"https://www.youtube.com/watch?v={video_id}"
    command = [
        sys.executable,
        "-m",
        "yt_dlp",
        "--skip-download",
        "--dump-single-json",
        "--no-warnings",
        "--no-playlist",
        "--socket-timeout",
        "15",
        url,
    ]
    started = time.time()
    result = {
        "id": video_id,
        "url": url,
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    try:
        proc = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace"
        )
    except subprocess.TimeoutExpired:
        result.update(status="rate_limit", evidence="yt-dlp zaman asimi", playable_in_embed=None)
        result["ms"] = int((time.time() - started) * 1000)
        return result

    if proc.returncode == 0:
        try:
            info = json.loads(proc.stdout)
        except json.JSONDecodeError:
            result.update(status="unknown", evidence="JSON cozulemedi", playable_in_embed=None)
        else:
            playable = info.get("playable_in_embed")
            availability = info.get("availability")
            result.update(
                title=info.get("title"),
                channel=info.get("channel"),
                duration=info.get("duration"),
                availability=availability,
                age_limit=info.get("age_limit"),
                live_status=info.get("live_status"),
                playable_in_embed=playable,
                evidence=f"playable_in_embed={playable} availability={availability}",
            )
            if playable is True:
                result["status"] = "ok"
            elif playable is False:
                result["status"] = "embed_disabled"
            else:
                result["status"] = "unknown"
                result["evidence"] = f"embed bilgisi yok; availability={availability}"
    else:
        stderr = proc.stderr or ""
        status = classify_error(stderr)
        if status == "blocked":
            reason = "YouTube dogrulama istedi (bot/oturum); erisim korumasi asilmadi"
        else:
            reason = " ".join(stderr.split())
        evidence = reason[:160] + (" ... " + reason[-160:] if len(reason) > 320 else "")
        result.update(status=status, evidence=evidence, playable_in_embed=None)
    result["ms"] = int((time.time() - started) * 1000)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default=None)
    parser.add_argument("--input", default=None)
    parser.add_argument("--out", default="docs/audits/trailer-audit")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=40)
    parser.add_argument("--ids", nargs="*", default=None, help="Sadece bu video ID'lerini dene")
    parser.add_argument("--limit", type=int, default=None, help="Benzersiz ID sayisini sinirla")
    parser.add_argument(
        "--reclassify",
        default=None,
        help="Mevcut raporu yeniden siniflandir (yt-dlp yaniti beklemeden, kayitli kanit metninden)",
    )
    args = parser.parse_args()

    if args.reclassify:
        report_path = Path(args.reclassify)
        report = json.loads(report_path.read_text(encoding="utf-8"))
        changed = 0
        for value in report["unique_videos"].values():
            if value.get("status") in {"deleted", "unavailable", "unknown", "rate_limit", "blocked"}:
                new_status = classify_error(value.get("evidence") or "")
                if new_status != "unknown" and new_status != value.get("status"):
                    value["status"] = new_status
                    changed += 1
        for entry in report["entries"]:
            if entry.get("video_id") in report["unique_videos"]:
                checked = report["unique_videos"][entry["video_id"]]
                entry["status"] = checked["status"]
                entry["playable_in_embed"] = checked.get("playable_in_embed")
        write_outputs(report, report_path.with_suffix(""))
        print(f"yeniden siniflandirilan={changed}")
        return 0

    if not args.api and not args.input:
        parser.error("--api veya --input gerekli")

    items = load_items(args.api, args.input)
    entries = []
    for item in items:
        video_id = parse_id(item.get("trailer_url"))
        entries.append(
            {
                "content_id": item.get("id"),
                "title": item.get("title"),
                "category": item.get("category"),
                "trailer_url": item.get("trailer_url"),
                "video_id": video_id,
            }
        )

    required = [entry for entry in entries if entry["video_id"]]
    all_ids = sorted({entry["video_id"] for entry in required})
    video_ids = all_ids
    if args.ids:
        video_ids = [video_id for video_id in video_ids if video_id in set(args.ids)]
    if args.limit:
        video_ids = video_ids[: args.limit]

    print(
        f"kayit={len(entries)} trailerli={len(required)} benzersiz_id={len(all_ids)} denenecek={len(video_ids)}",
        flush=True,
    )
    results: dict[str, dict] = {}
    if video_ids:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(check, video_id, args.timeout): video_id for video_id in video_ids}
            done = 0
            for future in as_completed(futures):
                video_id = futures[future]
                try:
                    results[video_id] = future.result()
                except Exception as exc:  # noqa: BLE001 - tek video taramayi durdurmasin
                    results[video_id] = {
                        "id": video_id,
                        "url": f"https://www.youtube.com/watch?v={video_id}",
                        "status": "unknown",
                        "evidence": f"hata: {exc}",
                        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "playable_in_embed": None,
                    }
                done += 1
                if done % 25 == 0 or done == len(video_ids):
                    ok = sum(1 for value in results.values() if value["status"] == "ok")
                    print(f"  ilerleme {done}/{len(video_ids)} ok={ok}", flush=True)

    for entry in entries:
        entry["status"] = "not_checked" if entry["video_id"] else "no_id"
        entry["evidence"] = "taranmadi" if entry["video_id"] else "trailer_url yok veya YouTube ID cozulemedi"
        if entry["video_id"] and entry["video_id"] in results:
            checked = results[entry["video_id"]]
            entry.update(
                status=checked["status"],
                evidence=checked.get("evidence"),
                playable_in_embed=checked.get("playable_in_embed"),
                availability=checked.get("availability"),
                age_limit=checked.get("age_limit"),
                checked_at=checked.get("checked_at"),
                video_title=checked.get("title"),
            )

    now = datetime.now(timezone.utc).astimezone()
    report = {
        "generated_at": now.isoformat(timespec="seconds"),
        "method": "yt-dlp (varsayilan web istemcisi), Turkiye IP; kanit: playable_in_embed + availability + hata metni",
        "source": args.api or args.input,
        "entries": entries,
        "unique_videos": results,
    }
    write_outputs(report, Path(args.out))
    return 0


def write_outputs(report: dict, output: Path) -> None:
    """JSON + CSV yazar ve ozet sayimlari basar."""
    entries = report["entries"]
    results = report["unique_videos"]
    output.parent.mkdir(parents=True, exist_ok=True)
    json_path = output.with_suffix(".json")
    csv_path = output.with_suffix(".csv")
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")

    columns = [
        "content_id",
        "title",
        "category",
        "trailer_url",
        "video_id",
        "status",
        "playable_in_embed",
        "availability",
        "age_limit",
        "video_title",
        "evidence",
        "checked_at",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(entries)

    counts: dict[str, int] = {}
    for entry in entries:
        counts[entry["status"]] = counts.get(entry["status"], 0) + 1
    unique_counts: dict[str, int] = {}
    for value in results.values():
        unique_counts[value["status"]] = unique_counts.get(value["status"], 0) + 1

    print(json.dumps({"kayit": counts, "benzersiz": unique_counts, "json": str(json_path), "csv": str(csv_path)}, ensure_ascii=False, indent=1))
    write_markdown(report, counts, unique_counts, output.with_suffix(".md"))


def write_markdown(report: dict, counts: dict, unique_counts: dict, path: Path) -> None:
    entries = report["entries"]
    broken = [
        entry
        for entry in entries
        if entry["status"] in {"deleted", "unavailable", "geo", "embed_disabled", "private", "age"}
    ]
    blocked = [entry for entry in entries if entry["status"] == "blocked"]
    working = [entry for entry in entries if entry["status"] == "ok"]

    def row(entry: dict) -> str:
        title = (entry.get("title") or "").replace("|", "/")
        return f"| {entry.get('content_id')} | {title} | {entry.get('category')} | {entry.get('status')} | {entry.get('video_id')} | {entry.get('trailer_url')} |"

    lines = [
        "# Fragman erisilebilirlik denetimi",
        "",
        f"- Tarih: {report['generated_at']}",
        f"- Yontem: {report['method']}",
        f"- Kaynak: {report['source']}",
        "",
        "## Ozet",
        "",
        "| Durum | Benzersiz video | Katalog kaydi |",
        "| --- | --- | --- |",
    ]
    for status in [
        "ok",
        "unavailable",
        "deleted",
        "geo",
        "embed_disabled",
        "private",
        "age",
        "blocked",
        "rate_limit",
        "unknown",
        "no_id",
        "not_checked",
    ]:
        if unique_counts.get(status) or counts.get(status):
            lines.append(f"| {status} ({STATUS_LABELS.get(status, status)}) | {unique_counts.get(status, 0)} | {counts.get(status, 0)} |")
    lines += [
        "",
        f"- Fragmani olmayan kayit: {counts.get('no_id', 0)} (bu denetimin konusu degil; arayuzde fragman dugmesi cikmaz).",
        f"- Bu URL ile oynatilamiyor: {len(broken)} kayit ({len({entry.get('video_id') for entry in broken})} benzersiz video).",
        f"  - Acik kaldirma kaniti (`deleted`): {counts.get('deleted', 0)} kayit.",
        f"  - Sebebi belirsiz erisilemez (`unavailable`): {counts.get('unavailable', 0)} kayit; "
        "YouTube yalnizca \"This video is not available\" dedi, silinme kanitlanmadi.",
        f"- Dogrulanamayan (YouTube bot/dogrulama engeli): {len(blocked)} kayit ({len({entry.get('video_id') for entry in blocked})} benzersiz video).",
        "",
        "## Bu URL ile oynatilamayan kayitlar",
        "",
        "Durumlar kanita gore ayrilir: `deleted` yalnizca acik kaldirma/hesap kapatma mesaji varsa;",
        "generic \"erisilemez\" yanitlari `unavailable` (sebep belirsiz) olarak isaretlenir.",
        "",
        "| ID | Eser | Kategori | Durum | Video ID | URL |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    lines += [row(entry) for entry in broken]
    lines += [
        "",
        "## Calisan ornekler",
        "",
        "| ID | Eser | Kategori | Video ID |",
        "| --- | --- | --- | --- |",
    ]
    lines += [f"| {entry.get('content_id')} | {entry.get('title')} | {entry.get('category')} | {entry.get('video_id')} |" for entry in working[:8]]
    lines += [
        "",
        "## Dogrulanamayanlar (tekrar denenmeli)",
        "",
        "YouTube, tarama ortasinda (yaklasik 200 istekten sonra) \"Sign in to confirm you're not a bot\" dogrulamasi istedi.",
        "Erisim korumasi asilmadi; bu kayitlar `blocked` olarak isaretlendi. Tekrar denemek icin:",
        "",
        "```",
        "python docs/tools/audit_trailers.py --api http://127.0.0.1:8000/api/contents \\",
        "  --out docs/audits/trailer-audit-<tarih> --workers 1 --ids <video-id ...>",
        "```",
        "",
        "## Sinirlamalar",
        "",
        "- `playable_in_embed` YouTube oynatici yanitindan gelir; embed yasagi ve yas siniri icin kanit kabul edildi.",
        "- Bolge engeli, istenen formatlar cozulurken gerçek akis asamasinda yakalanir (yalnizca HTTP 200/oEmbed sayilmadi).",
        "- Ayni video birden fazla eserde kullanilabiliyor; ozet hem benzersiz video hem kayit bazinda verilir.",
        "- `deleted` yalnizca acik kaldirma/hesap kapatma mesaji varsa kullanilir; generic \"not available\" `unavailable` (sebep belirsiz) sayilir.",
        "- \"Kesin bozuk\" ifadesi burada yalnizca \"URL bu baglamda oynatilamiyor\" anlamindadir; icerigin silindigi iddia edilmez.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
