#!/usr/bin/env python3
"""Add new YouTube uploads to data/videos.json from the channel's public RSS feed.

Runs daily in GitHub Actions. The feed lists the 15 most recent uploads.
New videos are added at the top and assigned to a learning path by keyword.
Existing entries only get their view count and date refreshed, so manual
edits to titles and summaries are kept.
"""
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEOS_FILE = ROOT / "data" / "videos.json"
PATHS_FILE = ROOT / "data" / "paths.json"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))

NS = {
    "a": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "m": "http://search.yahoo.com/mrss/",
}
UA = {"User-Agent": "Mozilla/5.0 (compatible; site-video-sync)"}
BOILERPLATE = re.compile(r"please do like, subscribe.*|the content is for educational purposes.*", re.I | re.S)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def is_short(video_id: str, title: str, desc: str) -> bool:
    """YouTube serves /shorts/<id> for Shorts and redirects for regular videos."""
    if "#shorts" in (title + desc).lower():
        return True
    opener = urllib.request.build_opener(NoRedirect)
    try:
        resp = opener.open(urllib.request.Request(f"https://www.youtube.com/shorts/{video_id}", headers=UA), timeout=15)
        return resp.status == 200
    except urllib.error.HTTPError:
        return False
    except Exception:
        return False


def clean_summary(desc: str, title: str) -> str:
    text = BOILERPLATE.sub("", desc or "")
    text = re.sub(r"#\w+", "", text)
    text = re.sub(r"https?://\S+", "", text)
    text = " ".join(text.split())
    if not text:
        return title
    sentences = re.split(r"(?<=[.!?])\s+", text)
    out = ""
    for s in sentences:
        if len(out) + len(s) > 220:
            break
        out = (out + " " + s).strip()
    return out or text[:217].rstrip() + "..."


def clean_title(title: str) -> str:
    title = re.sub(r"\s*#\w+", "", title)
    title = re.sub(r"\s*\|\s*(ApexSalesforceTutorials(\.com)?|Apex Salesforce Tutorials)\s*", " ", title, flags=re.I)
    title = re.sub(r"\s*-\s*(ApexSalesforceTutorials|Apex Salesforce Tutorials)\s*$", "", title, flags=re.I)
    return " ".join(title.split()).strip(" |-")


def classify(text: str, paths: list) -> str | None:
    text = text.lower()
    # Superbadge paths have very specific keywords, so check them first.
    # Then keep the order of data/paths.json.
    ordered = [p for p in paths if "superbadge" in p["slug"]] + [p for p in paths if "superbadge" not in p["slug"]]
    for p in ordered:
        if any(re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", text) for k in p["keywords"]):
            return p["slug"]
    return None


def main():
    feed_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={SITE['channel_id']}"
    try:
        raw = urllib.request.urlopen(urllib.request.Request(feed_url, headers=UA), timeout=30).read()
    except Exception as exc:
        print(f"Could not fetch feed, keeping existing data: {exc}")
        return 0

    videos = json.loads(VIDEOS_FILE.read_text(encoding="utf-8"))
    paths = json.loads(PATHS_FILE.read_text(encoding="utf-8"))
    by_id = {v["id"]: v for v in videos}
    added, updated, new_entries = [], 0, []

    for entry in ET.fromstring(raw).findall("a:entry", NS):
        vid = entry.findtext("yt:videoId", namespaces=NS)
        title = entry.findtext("a:title", namespaces=NS) or ""
        published = (entry.findtext("a:published", namespaces=NS) or "")[:10] or None
        desc = entry.findtext("m:group/m:description", namespaces=NS) or ""
        stats = entry.find("m:group/m:community/m:statistics", NS)
        views = int(stats.get("views", 0)) if stats is not None else 0

        if vid in by_id:
            v = by_id[vid]
            if views > v.get("views", 0):
                v["views"] = views
                updated += 1
            if not v.get("date") and published:
                v["date"] = published
                updated += 1
            continue

        entry_data = {
            "id": vid,
            "type": "short" if is_short(vid, title, desc) else "video",
            "date": published,
            "views": views,
            "title": clean_title(title),
            "summary": clean_summary(desc, clean_title(title)),
        }
        new_entries.append(entry_data)
        slug = classify(f"{title} {desc}", paths)
        if slug:
            for p in paths:
                if p["slug"] == slug and vid not in p["videos"]:
                    p["videos"].append(vid)
        added.append(f"{entry_data['title']} -> {slug or 'no path'}")

    if new_entries:
        new_entries.sort(key=lambda v: v["date"] or "", reverse=True)
        videos = new_entries + videos
        PATHS_FILE.write_text(json.dumps(paths, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if new_entries or updated:
        VIDEOS_FILE.write_text(
            "[\n" + ",\n".join("  " + json.dumps(v, ensure_ascii=False) for v in videos) + "\n]\n",
            encoding="utf-8")

    print(f"Added {len(added)} new video(s), refreshed {updated} field(s).")
    for line in added:
        print("  +", line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
