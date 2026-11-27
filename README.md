# ApexSalesforceTutorials website

A free Salesforce learning site for the [ApexSalesforceTutorials YouTube channel](https://www.youtube.com/@apexsalesforcetutorials). It has learning paths, a searchable video library and a blog. Video links open on YouTube, so views count toward the channel.

It is hosted free on GitHub Pages and needs no paid services or dependencies. The build is one Python script that uses only the standard library.

## How it works

| Path | What it is |
|---|---|
| `site.json` | Site name, description, channel ID and social links |
| `data/videos.json` | Every video and Short: title, summary, date, view count |
| `data/paths.json` | Learning paths, the videos in each (in order) and keywords for auto-sorting |
| `content/posts/*.md` | Blog posts in Markdown |
| `assets/` | CSS, JavaScript and the logo |
| `scripts/build.py` | Generates the site into `_site/` |
| `scripts/update_videos.py` | Adds new uploads from the channel's public RSS feed |
| `.github/workflows/deploy.yml` | Builds and deploys on every push and once a day |

**New uploads appear automatically.** Every day at 06:30 UTC, GitHub Actions reads the channel feed, adds new videos to `data/videos.json`, sorts them into a learning path by keyword, commits the change and redeploys. You can also run it any time from the Actions tab with **Run workflow**.

## Preview locally

```bash
python3 ~/apexsalesforcetutorials/scripts/preview.py
```

This builds the site, starts a local server and opens http://localhost:8000 in your browser. It works from any folder. Stop it with Ctrl+C.

A local build uses relative links, so `_site/index.html` also works if you open it straight from disk. The preview server is still the closer match to GitHub Pages. The GitHub Actions build sets `SITE_URL` and switches to absolute links automatically.

## First-time setup on GitHub

1. Create a new public repository on GitHub, for example `apexsalesforcetutorials`.
2. Push this folder:
   ```bash
   git init -b main
   git add .
   git commit -m "Initial site"
   git remote add origin https://github.com/<your-username>/apexsalesforcetutorials.git
   git push -u origin main
   ```
3. In the repository, go to **Settings > Pages** and set **Source** to **GitHub Actions**.
4. Go to **Actions**. The first run starts on its own. When it finishes, the site is live at `https://<your-username>.github.io/apexsalesforcetutorials/`.

### Choosing the site address

The site is hosted free on GitHub Pages. No custom domain is needed. The repository name sets the address:

| Repository name | Site address |
|---|---|
| `apexsalesforcetutorials` | `https://<your-username>.github.io/apexsalesforcetutorials/` |
| `<your-username>.github.io` | `https://<your-username>.github.io/` (shorter, one per account) |

Both work without changes. The workflow detects the address and uses it for links, the sitemap and social previews.

## Writing a blog post

Create `content/posts/my-post-slug.md`:

```markdown
---
title: Your post title
description: One or two sentences. This shows in Google results and link previews.
date: 2026-12-01
category: Apex
tags: Apex, Triggers
videos: ThODDrvBxD8, lMtVZ0qRCQ4
---

Intro paragraph.

## A section heading

Text, **bold**, `code`, [links](https://example.com) and lists.

{{video:ThODDrvBxD8}}
```

- `videos` lists YouTube video IDs shown in the "Watch on YouTube" sidebar. The first one is the post's preview image.
- `{{video:ID}}` on its own line adds a clickable video card in the article.
- Supported Markdown: `##`/`###` headings, paragraphs, bold, italics, inline code, fenced code blocks (`apex`, `js`, `html`, `sql`, `bash`), lists, tables, `>` callouts and links.
- Posts with a future `date` or `draft: true` are not published until that date (on the next daily build) or until you remove the draft flag.

## Editing videos and paths

- To fix a video's title or summary, edit it in `data/videos.json`. The daily sync never overwrites titles or summaries you have edited.
- To move a video to a different path or change the order, edit the `videos` list in `data/paths.json`.
- Videos without a `date` show no date. Add one as `"YYYY-MM-DD"` if you want it shown.

## Getting found on Google

After the first deploy:

1. Add the site in [Google Search Console](https://search.google.com/search-console).
2. To verify with the HTML tag method, paste the `content` value into `google_site_verification` in `site.json` and push.
3. Submit `sitemap.xml`.
4. Add the website link to your YouTube channel's links, video descriptions and LinkedIn profile. Links between the channel and the site help both rank.
