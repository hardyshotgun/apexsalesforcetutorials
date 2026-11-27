#!/usr/bin/env python3
"""Build the ApexSalesforceTutorials static site into _site/.

Uses only the Python standard library, so it runs the same on a laptop and in
GitHub Actions with nothing to install.

Environment variables (both optional):
  SITE_URL   Full public URL, e.g. https://<username>.github.io/apexsalesforcetutorials
             (default http://localhost:8000). Used for canonical links,
             sitemap and social previews.
  BASE_PATH  Path prefix when the site lives in a sub-folder, e.g.
             /apexsalesforcetutorials for a username.github.io project site.
"""
import datetime as dt
import html
import json
import math
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"

SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
VIDEOS = json.loads((ROOT / "data" / "videos.json").read_text(encoding="utf-8"))
PATHS = json.loads((ROOT / "data" / "paths.json").read_text(encoding="utf-8"))
VIDEO_BY_ID = {v["id"]: v for v in VIDEOS}

BASE = os.environ.get("BASE_PATH", "").rstrip("/")
SITE_URL = os.environ.get("SITE_URL", "http://localhost:8000").rstrip("/")
BUILD_DATE = dt.date.today()

e = html.escape


# ---------------------------------------------------------------- helpers

ROOT_TOKEN = "\x01ROOT\x01"
# Without SITE_URL (a local build) links become relative, so the site also works
# when opened straight from disk. GitHub Actions sets SITE_URL and gets absolute links.
RELATIVE = not os.environ.get("SITE_URL")


def url(path: str) -> str:
    """Internal link. Resolved per page in finalize()."""
    return ROOT_TOKEN + path


def finalize(page: str, depth: int) -> str:
    """Turn ROOT_TOKEN links into relative links (local) or BASE_PATH links (deployed)."""
    if not RELATIVE:
        return page.replace(ROOT_TOKEN, BASE)
    prefix = "../" * depth or "./"

    def rel(m):
        target = m.group(1).lstrip("/")
        if target == "" or target.endswith("/"):
            target += "index.html"  # file:// does not serve folder index pages
        return prefix + target

    return re.sub(re.escape(ROOT_TOKEN) + r"(/[^\"'\s<>)]*)", rel, page)


def abs_url(path: str) -> str:
    return SITE_URL + path


def slugify(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def yt_link(v: dict) -> str:
    if v["type"] == "short":
        return f"https://www.youtube.com/shorts/{v['id']}"
    return f"https://www.youtube.com/watch?v={v['id']}"


def thumb(vid: str, quality: str = "hqdefault") -> str:
    return f"https://i.ytimg.com/vi/{vid}/{quality}.jpg"


def fmt_views(n: int) -> str:
    if n >= 1000:
        s = f"{n / 1000:.1f}".rstrip("0").rstrip(".")
        return f"{s}K views"
    return f"{n} views"


def fmt_date(d) -> str:
    if not d:
        return ""
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    return d.strftime("%-d %b %Y") if sys.platform != "win32" else d.strftime("%d %b %Y")


def path_of_video(vid: str):
    for p in PATHS:
        if vid in p["videos"]:
            return p
    return None


ICONS = {
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7l1-8z"/>',
    "code": '<path d="m8 6-6 6 6 6M16 6l6 6-6 6"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L3 21l1.9-6.4A8 8 0 1 1 21 12z"/>',
    "badge": '<circle cx="12" cy="9" r="6"/><path d="m8.5 14-1.5 8 5-3 5 3-1.5-8"/>',
    "headset": '<path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="2" y="14" width="5" height="7" rx="2"/><rect x="17" y="14" width="5" height="7" rx="2"/>',
    "play": '<path d="M8 5v14l11-7z" fill="currentColor" stroke="none"/>',
    "youtube": '<path d="M22 8.2a3 3 0 0 0-2.1-2.1C18 5.6 12 5.6 12 5.6s-6 0-7.9.5A3 3 0 0 0 2 8.2 31 31 0 0 0 1.6 12 31 31 0 0 0 2 15.8a3 3 0 0 0 2.1 2.1c1.9.5 7.9.5 7.9.5s6 0 7.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .4-3.8 31 31 0 0 0-.4-3.8z" fill="currentColor" stroke="none"/><path d="m10 15 5-3-5-3z" fill="var(--yt-play)" stroke="none"/>',
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "rss": '<path d="M4 11a9 9 0 0 1 9 9M4 4a16 16 0 0 1 16 16"/><circle cx="5" cy="19" r="1" fill="currentColor"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
}


def icon(name: str, cls: str = "icon") -> str:
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONS[name]}</svg>')


# ---------------------------------------------------------------- markdown

def _link(m):
    text, href = m.group(1), m.group(2)
    if href.startswith("/"):
        return f'<a href="{url(href)}">{text}</a>'
    if href.startswith("http"):
        return f'<a href="{href}" target="_blank" rel="noopener">{text}</a>'
    return f'<a href="{href}">{text}</a>'


def inline(text: str) -> str:
    # Swap code spans for placeholders so bold, italics and links can wrap them
    codes = []

    def stash(m):
        codes.append("<code>" + e(m.group(1)) + "</code>")
        return f"\x00{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", stash, text)
    s = e(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", _link, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?![\s*])(.+?)(?<![\s*])\*(?![\w*])", r"<em>\1</em>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


BLOCK_START = re.compile(r"^(#{2,4}\s|```|>|\||\s*([-*]|\d+\.)\s|\{\{|---+\s*$)")


def markdown(md: str):
    """Convert the Markdown subset used in posts. Returns (html, toc)."""
    lines = md.replace("\r\n", "\n").split("\n")
    out, toc, i = [], [], 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            lang = stripped[3:].strip() or "plaintext"
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            label = {"apex": "Apex", "js": "JavaScript", "javascript": "JavaScript",
                     "html": "HTML", "sql": "SOQL", "bash": "Shell", "json": "JSON"}.get(lang, lang.upper())
            hl = "java" if lang == "apex" else lang
            out.append(f'<figure class="code"><figcaption>{e(label)}</figcaption>'
                       f'<pre><code class="language-{e(hl)}">{e(chr(10).join(buf))}</code></pre></figure>')
            continue

        m = re.match(r"^(#{2,4})\s+(.*)$", line)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            hid = slugify(text)
            if level == 2:
                toc.append((hid, re.sub(r"[`*]", "", text)))
            out.append(f'<h{level} id="{hid}"><a class="anchor" href="#{hid}" aria-hidden="true">#</a>{inline(text)}</h{level}>')
            i += 1
            continue

        m = re.match(r"^\{\{\s*video:\s*([\w-]+)\s*\}\}$", stripped)
        if m:
            v = VIDEO_BY_ID.get(m.group(1))
            if v:
                out.append(video_inline(v))
            i += 1
            continue

        if re.match(r"^---+$", stripped):
            out.append("<hr>")
            i += 1
            continue

        if stripped.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            paras = "\n".join(buf).split("\n\n")
            body = "".join(f"<p>{inline(' '.join(p.split(chr(10))))}</p>" for p in paras if p.strip())
            out.append(f'<aside class="callout">{body}</aside>')
            continue

        if stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.match(r"^:?-+:?$", c) for c in r)]
            t = "<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(f'<div class="table-wrap"><table>{t}</tbody></table></div>')
            continue

        m = re.match(r"^\s*([-*]|\d+\.)\s+(.*)$", line)
        if m:
            ordered = m.group(1)[0].isdigit()
            items = []
            while i < len(lines):
                lm = re.match(r"^\s*([-*]|\d+\.)\s+(.*)$", lines[i])
                if lm:
                    items.append(lm.group(2))
                elif lines[i].startswith("  ") and lines[i].strip() and items:
                    items[-1] += " " + lines[i].strip()
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(it)}</li>" for it in items) + f"</{tag}>")
            continue

        buf = [stripped]
        i += 1
        while i < len(lines) and lines[i].strip() and not BLOCK_START.match(lines[i]):
            buf.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")

    return "\n".join(out), toc


def parse_post(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        raise SystemExit(f"{path.name}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    for key in ("title", "description", "date", "category"):
        if not meta.get(key):
            raise SystemExit(f"{path.name}: front matter needs '{key}'")
    body = m.group(2)
    content, toc = markdown(body)
    words = len(re.findall(r"\w+", body))
    return {
        **meta,
        "slug": meta.get("slug") or path.stem,
        "date": dt.date.fromisoformat(meta["date"]),
        "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
        "videos": [v.strip() for v in meta.get("videos", "").split(",") if v.strip() in VIDEO_BY_ID],
        "html": content,
        "toc": toc,
        "minutes": max(1, math.ceil(words / 220)),
        "draft": meta.get("draft", "false").lower() == "true",
    }


# ---------------------------------------------------------------- components

def video_card(v: dict, index: int | None = None) -> str:
    p = path_of_video(v["id"])
    kind = "Short" if v["type"] == "short" else "Video"
    meta = [fmt_views(v["views"])] if v.get("views") else []
    if v.get("date"):
        meta.append(fmt_date(v["date"]))
    num = f'<span class="step">{index}</span>' if index is not None else ""
    search = e(f"{v['title']} {v.get('summary', '')} {p['title'] if p else ''}".lower())
    return f'''<a class="vcard{' is-short' if v['type'] == 'short' else ''}" href="{yt_link(v)}" target="_blank" rel="noopener"
  data-path="{p['slug'] if p else 'other'}" data-type="{v['type']}" data-views="{v.get('views', 0)}" data-search="{search}">
  <div class="vthumb">{num}<img src="{thumb(v['id'])}" alt="" loading="lazy" width="480" height="360">
    <span class="vkind">{kind}</span><span class="vplay">{icon('play')}</span></div>
  <div class="vbody">
    <h3>{e(v['title'])}</h3>
    <p>{e(v.get('summary', ''))}</p>
    <div class="vmeta">{' · '.join(meta)}<span class="vcta">Watch on YouTube {icon('external', 'icon sm')}</span></div>
  </div>
</a>'''


def video_inline(v: dict) -> str:
    kind = "Short" if v["type"] == "short" else "Video"
    return f'''<a class="vinline" href="{yt_link(v)}" target="_blank" rel="noopener">
  <span class="vinline-thumb"><img src="{thumb(v['id'], 'mqdefault')}" alt="" loading="lazy" width="320" height="180"><span class="vplay">{icon('play')}</span></span>
  <span class="vinline-body"><span class="eyebrow">Watch the {kind.lower()}</span><strong>{e(v['title'])}</strong><span class="muted">{e(v.get('summary', ''))}</span></span>
</a>'''


def post_card(p: dict, large: bool = False) -> str:
    img = ""
    if p["videos"]:
        img = f'<div class="pthumb"><img src="{thumb(p["videos"][0])}" alt="" loading="lazy" width="480" height="360"></div>'
    return f'''<a class="pcard{' pcard-lg' if large else ''}" href="{url('/blog/' + p['slug'] + '/')}" data-cat="{e(slugify(p['category']))}">
  {img}
  <div class="pbody">
    <span class="eyebrow">{e(p['category'])}</span>
    <h3>{e(p['title'])}</h3>
    <p>{e(p['description'])}</p>
    <div class="pmeta">{fmt_date(p['date'])} · {p['minutes']} min read</div>
  </div>
</a>'''


def path_card(p: dict) -> str:
    vids = [VIDEO_BY_ID[v] for v in p["videos"] if v in VIDEO_BY_ID]
    thumbs = "".join(f'<img src="{thumb(v["id"], "mqdefault")}" alt="" loading="lazy" width="320" height="180">' for v in vids[:3])
    return f'''<a class="pathcard" href="{url('/paths/' + p['slug'] + '/')}">
  <div class="pathcard-top"><span class="pathicon">{icon(p['icon'])}</span><span class="pill">{len(vids)} lessons</span></div>
  <h3>{e(p['title'])}</h3>
  <p>{e(p['summary'])}</p>
  <div class="paththumbs">{thumbs}</div>
  <span class="textlink">Start the path {icon('arrow', 'icon sm')}</span>
</a>'''


def subscribe_band() -> str:
    return f'''<section class="band">
  <div class="wrap band-inner">
    <img class="band-avatar" src="{url('/assets/logo.jpg')}" alt="{e(SITE['name'])} channel logo" width="88" height="88" loading="lazy">
    <div>
      <h2>New lessons every month on YouTube</h2>
      <p>Subscribe to get interview prep, superbadge walkthroughs and release breakdowns as soon as they go live.</p>
    </div>
    <a class="btn btn-yt" href="{SITE['channel_url']}?sub_confirmation=1" target="_blank" rel="noopener">{icon('youtube')} Subscribe</a>
  </div>
</section>'''


# ---------------------------------------------------------------- layout

NAV = [("/paths/", "Learning paths"), ("/blog/", "Blog"), ("/videos/", "Videos"), ("/about/", "About")]


def layout(*, title: str, description: str, path: str, body: str, og_image: str | None = None,
           og_type: str = "website", jsonld: list | None = None, active: str = "") -> str:
    full_title = title if title == SITE["name"] else f"{title} | {SITE['name']}"
    og_image = og_image or abs_url("/assets/logo.jpg")
    nav = "".join(
        f'<a href="{url(href)}"{" aria-current=page" if active == href else ""}>{label}</a>' for href, label in NAV)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    verify = (f'<meta name="google-site-verification" content="{e(SITE["google_site_verification"])}">'
              if SITE.get("google_site_verification") else "")
    social = SITE["social"]
    year = BUILD_DATE.year
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{abs_url(path)}">
<meta property="og:site_name" content="{e(SITE['name'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{abs_url(path)}">
<meta property="og:image" content="{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1220">
{verify}
<link rel="icon" href="{url('/assets/favicon.jpg')}" type="image/jpeg">
<link rel="apple-touch-icon" href="{url('/assets/logo.jpg')}">
<link rel="alternate" type="application/rss+xml" title="{e(SITE['name'])} blog" href="{url('/feed.xml')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{url('/assets/style.css')}?v={BUILD_DATE:%Y%m%d}">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(_){{}}</script>
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{url('/')}"><img src="{url('/assets/favicon.jpg')}" alt="" width="40" height="40"><span>Apex<b>Salesforce</b>Tutorials</span></a>
    <nav class="nav" id="nav" aria-label="Main">{nav}</nav>
    <div class="header-actions">
      <button class="iconbtn" id="theme-toggle" type="button" aria-label="Toggle dark mode">{icon('moon', 'icon i-moon')}{icon('sun', 'icon i-sun')}</button>
      <a class="btn btn-yt btn-sm" href="{SITE['channel_url']}?sub_confirmation=1" target="_blank" rel="noopener">{icon('youtube')}<span>Subscribe</span></a>
      <button class="iconbtn menu-btn" id="menu-toggle" type="button" aria-label="Open menu" aria-controls="nav" aria-expanded="false">{icon('menu')}</button>
    </div>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <a class="brand" href="{url('/')}"><img src="{url('/assets/favicon.jpg')}" alt="" width="36" height="36"><span>Apex<b>Salesforce</b>Tutorials</span></a>
      <p class="muted">{e(SITE['tagline'])}. Free tutorials for Salesforce admins and developers.</p>
      <div class="socials">
        <a href="{social['youtube']}" target="_blank" rel="noopener" aria-label="YouTube">{icon('youtube')}</a>
        <a href="{social['instagram']}" target="_blank" rel="noopener" aria-label="Instagram">{icon('instagram')}</a>
        <a href="{social['linkedin']}" target="_blank" rel="noopener" aria-label="LinkedIn">{icon('linkedin')}</a>
        <a href="{url('/feed.xml')}" aria-label="RSS feed">{icon('rss')}</a>
      </div>
    </div>
    <div>
      <h4>Learn</h4>
      {''.join(f'<a href="{url("/paths/" + p["slug"] + "/")}">{e(p["title"])}</a>' for p in PATHS)}
    </div>
    <div>
      <h4>Site</h4>
      <a href="{url('/blog/')}">Blog</a><a href="{url('/videos/')}">All videos</a><a href="{url('/about/')}">About</a>
      <a href="{social['topmate']}" target="_blank" rel="noopener">Book a 1:1 session</a>
    </div>
  </div>
  <div class="wrap footnote muted">© {year} {e(SITE['name'])}. Not affiliated with or endorsed by Salesforce, Inc. Salesforce, Trailhead and related marks are trademarks of Salesforce, Inc.</div>
</footer>
<script src="{url('/assets/app.js')}?v={BUILD_DATE:%Y%m%d}" defer></script>
</body>
</html>
'''


def write(path: str, content: str):
    target = OUT / path.lstrip("/")
    if path.endswith("/"):
        target = target / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    depth = len([s for s in path.strip("/").split("/") if s]) if path.endswith("/") else 0
    target.write_text(finalize(content, depth), encoding="utf-8")


# ---------------------------------------------------------------- pages

def org_ld():
    return {
        "@context": "https://schema.org", "@type": "Organization", "name": SITE["name"],
        "url": abs_url("/"), "logo": abs_url("/assets/logo.jpg"),
        "sameAs": list(SITE["social"].values()),
    }


def build_home(posts):
    long_videos = [v for v in VIDEOS if v["type"] == "video"]
    popular = sorted(VIDEOS, key=lambda v: v.get("views", 0), reverse=True)[:6]
    latest_video = long_videos[0]
    lead, rest = posts[0], posts[1:5]
    hero_thumbs = "".join(
        f'<img src="{thumb(v["id"], "mqdefault")}" alt="" width="320" height="180" style="--i:{n}">'
        for n, v in enumerate(popular[:4]))
    body = f'''
<section class="hero">
  <div class="wrap hero-inner">
    <div class="hero-copy">
      <span class="eyebrow">Free Salesforce training</span>
      <h1>Learn Salesforce the hands-on way, <span class="grad">one iced coffee at a time</span></h1>
      <p class="lead">Step-by-step videos and plain-English guides on Apex, Lightning Web Components, Flow and Service Cloud. Built for admins and developers getting ready for interviews, superbadges and real projects.</p>
      <div class="hero-ctas">
        <a class="btn btn-primary" href="{url('/paths/')}">Pick a learning path {icon('arrow', 'icon sm')}</a>
        <a class="btn btn-yt" href="{SITE['channel_url']}?sub_confirmation=1" target="_blank" rel="noopener">{icon('youtube')} Subscribe on YouTube</a>
      </div>
      <dl class="stats">
        <div><dt>Video lessons</dt><dd>{len(VIDEOS)}</dd></div>
        <div><dt>Learning paths</dt><dd>{len(PATHS)}</dd></div>
        <div><dt>In-depth guides</dt><dd>{len(posts)}</dd></div>
      </dl>
    </div>
    <a class="hero-feature" href="{yt_link(latest_video)}" target="_blank" rel="noopener">
      <div class="hero-stack" aria-hidden="true">{hero_thumbs}</div>
      <div class="hero-player">
        <img src="{thumb(latest_video['id'], 'hqdefault')}" alt="" width="480" height="360">
        <span class="vplay big">{icon('play')}</span>
      </div>
      <div class="hero-caption"><span class="eyebrow">Latest video</span><strong>{e(latest_video['title'])}</strong></div>
    </a>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <div><span class="eyebrow">Learning paths</span><h2>Follow a path, not a playlist</h2>
      <p class="muted">Videos grouped in the order that makes sense to learn them.</p></div>
      <a class="textlink" href="{url('/paths/')}">All paths {icon('arrow', 'icon sm')}</a>
    </div>
    <div class="grid grid-3">{''.join(path_card(p) for p in PATHS[:3])}</div>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    <div class="section-head">
      <div><span class="eyebrow">From the blog</span><h2>Guides and Salesforce news</h2>
      <p class="muted">Written explanations you can skim, bookmark and come back to.</p></div>
      <a class="textlink" href="{url('/blog/')}">All articles {icon('arrow', 'icon sm')}</a>
    </div>
    <div class="blog-lead">
      {post_card(lead, large=True)}
      <div class="grid grid-2">{''.join(post_card(p) for p in rest)}</div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <div><span class="eyebrow">Most watched</span><h2>What learners are watching</h2></div>
      <a class="textlink" href="{url('/videos/')}">Browse all {len(VIDEOS)} videos {icon('arrow', 'icon sm')}</a>
    </div>
    <div class="grid grid-3">{''.join(video_card(v) for v in popular)}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="mentor">
      <div>
        <span class="eyebrow">1:1 help</span>
        <h2>Stuck on an interview, a superbadge or a career move?</h2>
        <p>Book a session for mock interviews, resume reviews or a walk through the problem you are stuck on.</p>
      </div>
      <a class="btn btn-primary" href="{SITE['social']['topmate']}" target="_blank" rel="noopener">{icon('calendar')} Book on Topmate</a>
    </div>
  </div>
</section>
{subscribe_band()}'''
    website_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"], "url": abs_url("/"),
                  "description": SITE["description"]}
    write("/", layout(title=SITE["name"], description=SITE["description"], path="/", body=body,
                      jsonld=[website_ld, org_ld()]))


def build_paths(posts):
    cards = "".join(path_card(p) for p in PATHS)
    body = f'''
<section class="page-head"><div class="wrap">
  <span class="eyebrow">Learning paths</span>
  <h1>Pick where you want to go</h1>
  <p class="lead">Each path puts the videos in the order to learn them. Lessons open on YouTube, so your progress and comments stay with your account.</p>
</div></section>
<section class="section tight"><div class="wrap grid grid-3">{cards}</div></section>
{subscribe_band()}'''
    write("/paths/", layout(title="Salesforce learning paths", path="/paths/", active="/paths/", body=body,
                            description="Structured Salesforce learning paths: LWC, Apex and integration, admin interview prep, and Apex Specialist and Service Cloud Specialist superbadge walkthroughs."))

    for p in PATHS:
        vids = [VIDEO_BY_ID[v] for v in p["videos"] if v in VIDEO_BY_ID]
        related = [po for po in posts if set(po["videos"]) & set(p["videos"])][:3]
        rel_html = ""
        if related:
            rel_html = f'''<section class="section alt"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">Read alongside</span><h2>Related guides</h2></div></div>
  <div class="grid grid-3">{''.join(post_card(r) for r in related)}</div></div></section>'''
        others = "".join(
            f'<a class="chip" href="{url("/paths/" + o["slug"] + "/")}">{e(o["title"])}</a>' for o in PATHS if o is not p)
        body = f'''
<section class="page-head"><div class="wrap">
  <a class="crumb" href="{url('/paths/')}">Learning paths</a>
  <div class="path-title"><span class="pathicon lg">{icon(p['icon'])}</span><h1>{e(p['title'])}</h1></div>
  <p class="lead">{e(p['summary'])}</p>
  <div class="path-meta"><span class="pill">{len(vids)} lessons</span><span class="pill">{e(p['level'])}</span><span class="pill">Free on YouTube</span></div>
</div></section>
<section class="section tight"><div class="wrap">
  <ol class="lesson-list">{''.join(f'<li>{video_card(v, n + 1)}</li>' for n, v in enumerate(vids))}</ol>
</div></section>
{rel_html}
<section class="section tight"><div class="wrap"><h2 class="h3">Other paths</h2><div class="chips">{others}</div></div></section>
{subscribe_band()}'''
        item_list = {
            "@context": "https://schema.org", "@type": "ItemList", "name": p["title"],
            "itemListElement": [{"@type": "ListItem", "position": n + 1, "url": yt_link(v), "name": v["title"]}
                                for n, v in enumerate(vids)],
        }
        write(f"/paths/{p['slug']}/", layout(
            title=f"{p['title']}: free video path", description=p["summary"], path=f"/paths/{p['slug']}/",
            body=body, active="/paths/", og_image=thumb(vids[0]["id"]) if vids else None, jsonld=[item_list]))


def build_videos():
    chips = '<button class="chip is-active" data-filter="all" type="button">All</button>' + "".join(
        f'<button class="chip" data-filter="{p["slug"]}" type="button">{e(p["short"])}</button>' for p in PATHS)
    body = f'''
<section class="page-head"><div class="wrap">
  <span class="eyebrow">Video library</span>
  <h1>Every tutorial in one place</h1>
  <p class="lead">Search {len(VIDEOS)} videos and Shorts. Pick one to watch it on YouTube.</p>
</div></section>
<section class="section tight"><div class="wrap">
  <div class="toolbar">
    <label class="search">{icon('search')}<input id="vsearch" type="search" placeholder="Search: LWC, governor limits, superbadge..." aria-label="Search videos"></label>
    <div class="seg" role="group" aria-label="Format">
      <button type="button" class="is-active" data-type="all">All</button>
      <button type="button" data-type="video">Videos</button>
      <button type="button" data-type="short">Shorts</button>
    </div>
    <label class="sort">Sort <select id="vsort"><option value="new">Newest</option><option value="popular">Most viewed</option></select></label>
  </div>
  <div class="chips" id="vchips">{chips}</div>
  <p class="muted count" id="vcount" aria-live="polite"></p>
  <div class="grid grid-3" id="vgrid">{''.join(video_card(v) for v in VIDEOS)}</div>
  <p class="empty muted" id="vempty" hidden>No videos match. Try a broader search.</p>
</div></section>
{subscribe_band()}'''
    write("/videos/", layout(title="All Salesforce video tutorials", path="/videos/", active="/videos/", body=body,
                             description=f"Search {len(VIDEOS)} free Salesforce video tutorials and Shorts on Apex, LWC, Flow, integration, interview questions and superbadges."))


def build_blog(posts):
    cats = sorted({p["category"] for p in posts})
    chips = '<button class="chip is-active" data-cat="all" type="button">All</button>' + "".join(
        f'<button class="chip" data-cat="{slugify(c)}" type="button">{e(c)}</button>' for c in cats)
    body = f'''
<section class="page-head"><div class="wrap">
  <span class="eyebrow">Blog</span>
  <h1>Salesforce guides and news</h1>
  <p class="lead">Release breakdowns, security news and how-to guides with code, each linked to a video when there is one.</p>
</div></section>
<section class="section tight"><div class="wrap">
  <div class="chips" id="bchips">{chips}</div>
  <div class="grid grid-3" id="bgrid">{''.join(post_card(p) for p in posts)}</div>
</div></section>
{subscribe_band()}'''
    write("/blog/", layout(title="Salesforce blog: guides and news", path="/blog/", active="/blog/", body=body,
                           description="Salesforce guides and news: release features, Apex and LWC how-tos, connected app security and career advice for admins and developers."))

    for idx, p in enumerate(posts):
        toc = ""
        if len(p["toc"]) >= 3:
            toc = '<nav class="toc" aria-label="On this page"><h4>On this page</h4>' + "".join(
                f'<a href="#{hid}">{e(t)}</a>' for hid, t in p["toc"]) + "</nav>"
        vids = [VIDEO_BY_ID[v] for v in p["videos"]]
        watch = ""
        if vids:
            watch = '<div class="side-box"><h4>Watch on YouTube</h4>' + "".join(
                f'<a class="side-video" href="{yt_link(v)}" target="_blank" rel="noopener"><img src="{thumb(v["id"], "mqdefault")}" alt="" loading="lazy" width="320" height="180"><span>{e(v["title"])}</span></a>'
                for v in vids[:4]) + "</div>"
        same = [o for o in posts if o is not p and o["category"] == p["category"]]
        related = (same + [o for o in posts if o is not p and o not in same])[:3]
        tags = "".join(f'<span class="tag">{e(t)}</span>' for t in p["tags"])
        body = f'''
<article class="post">
  <header class="post-head"><div class="wrap post-head-inner">
    <a class="crumb" href="{url('/blog/')}">Blog</a> <span class="eyebrow inline">{e(p['category'])}</span>
    <h1>{e(p['title'])}</h1>
    <p class="lead">{e(p['description'])}</p>
    <div class="post-meta"><img src="{url('/assets/logo.jpg')}" alt="" width="36" height="36"><span>{e(SITE['name'])}</span><span>·</span><time datetime="{p['date'].isoformat()}">{fmt_date(p['date'])}</time><span>·</span><span>{icon('clock', 'icon sm')} {p['minutes']} min read</span></div>
  </div></header>
  <div class="wrap post-layout">
    <div class="prose">{p['html']}
      <div class="tags">{tags}</div>
      <aside class="post-cta">
        <div><strong>Learn this faster on video</strong><p class="muted">Short, practical Salesforce lessons every month.</p></div>
        <a class="btn btn-yt" href="{SITE['channel_url']}?sub_confirmation=1" target="_blank" rel="noopener">{icon('youtube')} Subscribe</a>
      </aside>
    </div>
    <aside class="post-side">{toc}{watch}</aside>
  </div>
</article>
<section class="section alt"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">Keep reading</span><h2>Related articles</h2></div></div>
  <div class="grid grid-3">{''.join(post_card(r) for r in related)}</div>
</div></section>'''
        article_ld = {
            "@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
            "description": p["description"], "datePublished": p["date"].isoformat(),
            "dateModified": p.get("updated", p["date"].isoformat()),
            "mainEntityOfPage": abs_url(f"/blog/{p['slug']}/"),
            "image": thumb(vids[0]["id"]) if vids else abs_url("/assets/logo.jpg"),
            "author": {"@type": "Organization", "name": SITE["name"], "url": abs_url("/")},
            "publisher": {"@type": "Organization", "name": SITE["name"], "logo": {"@type": "ImageObject", "url": abs_url("/assets/logo.jpg")}},
            "keywords": ", ".join(p["tags"]),
        }
        write(f"/blog/{p['slug']}/", layout(
            title=p["title"], description=p["description"], path=f"/blog/{p['slug']}/", body=body, active="/blog/",
            og_type="article", og_image=thumb(vids[0]["id"]) if vids else None, jsonld=[article_ld]))


def build_about():
    s = SITE["social"]
    body = f'''
<section class="page-head"><div class="wrap narrow about">
  <img class="about-avatar" src="{url('/assets/logo.jpg')}" alt="{e(SITE['name'])} logo" width="120" height="120">
  <span class="eyebrow">About</span>
  <h1>Salesforce, explained the way you will use it</h1>
  <p class="lead">{e(SITE['name'])} helps people learn the Salesforce platform, from their first object to their first production deployment.</p>
</div></section>
<section class="section tight"><div class="wrap narrow prose">
  <p>Whether you are a beginner or already work on the platform, you will find tips, tutorials and explanations on CRM, AI, data and code. The channel started with interview prep and superbadge walkthroughs, because those are the two places where most people get stuck when breaking into Salesforce.</p>
  <h2 id="what-you-will-find">What you will find here</h2>
  <ul>
    <li><strong>Learning paths</strong> that put the videos in the order to learn them.</li>
    <li><strong>Guides</strong> with working code you can copy into a Developer Edition org.</li>
    <li><strong>Release and news breakdowns</strong> that explain what changed and what it means for admins and developers.</li>
    <li><strong>Interview prep</strong> for admin, LWC, Flow and integration roles.</li>
  </ul>
  <h2 id="connect">Connect</h2>
  <div class="connect">
    <a class="connect-card" href="{s['youtube']}?sub_confirmation=1" target="_blank" rel="noopener">{icon('youtube')}<span><strong>YouTube</strong><small>Tutorials and Shorts</small></span></a>
    <a class="connect-card" href="{s['linkedin']}" target="_blank" rel="noopener">{icon('linkedin')}<span><strong>LinkedIn</strong><small>Updates and articles</small></span></a>
    <a class="connect-card" href="{s['instagram']}" target="_blank" rel="noopener">{icon('instagram')}<span><strong>Instagram</strong><small>Quick tips</small></span></a>
    <a class="connect-card" href="{s['topmate']}" target="_blank" rel="noopener">{icon('calendar')}<span><strong>Topmate</strong><small>Book a 1:1 session</small></span></a>
  </div>
  <p class="muted small">This site is an independent learning resource and is not affiliated with or endorsed by Salesforce, Inc.</p>
</div></section>'''
    write("/about/", layout(title="About", path="/about/", active="/about/", body=body,
                            description=f"About {SITE['name']}: free Salesforce tutorials, interview prep and superbadge walkthroughs on YouTube.",
                            jsonld=[org_ld()]))


def build_404():
    body = f'''<section class="page-head center"><div class="wrap narrow">
  <span class="eyebrow">404</span><h1>This page hit a governor limit</h1>
  <p class="lead">We could not find that page. It may have moved.</p>
  <div class="hero-ctas center"><a class="btn btn-primary" href="{url('/')}">Go home</a><a class="btn btn-ghost" href="{url('/videos/')}">Browse videos</a></div>
</div></section>'''
    page = layout(title="Page not found", description="Page not found.", path="/404.html", body=body)
    (OUT / "404.html").write_text(finalize(page, 0), encoding="utf-8")


def build_feeds(posts):
    pages = ["/", "/paths/", "/blog/", "/videos/", "/about/"] + [f"/paths/{p['slug']}/" for p in PATHS]
    urls = [f"<url><loc>{abs_url(pth)}</loc><lastmod>{BUILD_DATE.isoformat()}</lastmod></url>" for pth in pages]
    urls += [f"<url><loc>{abs_url('/blog/' + p['slug'] + '/')}</loc><lastmod>{p.get('updated', p['date'].isoformat())}</lastmod></url>" for p in posts]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {abs_url('/sitemap.xml')}\n", encoding="utf-8")

    def rfc822(d):
        return dt.datetime.combine(d, dt.time(9)).strftime("%a, %d %b %Y %H:%M:%S +0000")
    items = "".join(f'''
  <item><title>{e(p['title'])}</title><link>{abs_url('/blog/' + p['slug'] + '/')}</link>
  <guid>{abs_url('/blog/' + p['slug'] + '/')}</guid><pubDate>{rfc822(p['date'])}</pubDate>
  <category>{e(p['category'])}</category><description>{e(p['description'])}</description></item>''' for p in posts[:20])
    (OUT / "feed.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>{e(SITE['name'])}</title><link>{abs_url('/')}</link><description>{e(SITE['description'])}</description>
  <language>en</language>{items}
</channel></rss>
''', encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("")

    posts = [parse_post(f) for f in sorted((ROOT / "content" / "posts").glob("*.md"))]
    posts = [p for p in posts if not p["draft"] and p["date"] <= BUILD_DATE]
    posts.sort(key=lambda p: (p["date"], p.get("order", "0")), reverse=True)

    build_home(posts)
    build_paths(posts)
    build_videos()
    build_blog(posts)
    build_about()
    build_404()
    build_feeds(posts)
    count = sum(1 for _ in OUT.rglob("*.html"))
    print(f"Built {count} pages, {len(posts)} posts, {len(VIDEOS)} videos -> {OUT}")


if __name__ == "__main__":
    main()
