#!/usr/bin/env python3
"""Render notable.md into the static homepage and its Markdown representation."""
from html import escape, unescape
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import json
import re

import markdown

ROOT = Path(__file__).resolve().parents[1]

HARTA_NAV = [
    ("overview", "/harta", "Overview"),
    ("support", "/harta/support", "Support"),
    ("privacy", "/harta/privacy", "Privacy"),
]

HARTA_APP_STORE_URL = "https://apps.apple.com/app/id6825061790"

HARTA_SCREENSHOTS = [
    ("/images/harta-screen-map.jpg", "Harta map view"),
    ("/images/harta-screen-places.jpg", "Harta saved places list"),
    ("/images/harta-screen-route.jpg", "Harta route preview with walking, cycling, and driving options"),
]

HARTA_PAGES = [
    {
        "output": "harta",
        "source": "content/harta/index.md",
        "page_title": "Harta — Curious Fish",
        "heading": "Harta",
        "intro": "Maps, saved places, and directions for iPhone, iPad, and CarPlay.",
        "meta_description": "Harta is a simple maps and navigation app for iPhone, iPad, and CarPlay.",
        "breadcrumb_html": '<a href="/">curiousfish.org</a> / harta',
        "breadcrumb_md": "[curiousfish.org](/) / harta",
        "show_icon": True,
        "show_app_store_button": True,
        "show_screenshots": True,
        "nav_key": "overview",
    },
    {
        "output": "harta/support",
        "source": "content/harta/support.md",
        "page_title": "Harta Support — Curious Fish",
        "heading": "Harta support",
        "intro": "Help and common questions for Harta on iPhone, iPad, and CarPlay.",
        "meta_description": "Support and common questions for Harta on iPhone, iPad, and CarPlay.",
        "breadcrumb_html": '<a href="/">curiousfish.org</a> / <a href="/harta">harta</a> / support',
        "breadcrumb_md": "[curiousfish.org](/) / [harta](/harta) / support",
        "show_icon": False,
        "show_app_store_button": False,
        "show_screenshots": False,
        "nav_key": "support",
    },
    {
        "output": "harta/privacy",
        "source": "content/harta/privacy.md",
        "page_title": "Harta Privacy Policy — Curious Fish",
        "heading": "Harta privacy policy",
        "intro": "How Harta handles location, search, voice input, and iCloud sharing.",
        "meta_description": "Privacy policy for Harta on iPhone, iPad, and CarPlay.",
        "breadcrumb_html": '<a href="/">curiousfish.org</a> / <a href="/harta">harta</a> / privacy',
        "breadcrumb_md": "[curiousfish.org](/) / [harta](/harta) / privacy",
        "show_icon": False,
        "show_app_store_button": False,
        "show_screenshots": False,
        "nav_key": "privacy",
    },
]


def parse_timestamp(value: str) -> datetime:
    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError("Activity timestamps must include a timezone")
    return timestamp.astimezone(timezone.utc)


def activity_age(value: str | None, as_of: datetime) -> str:
    if not value:
        return "Unknown"
    days = max(0, (as_of.astimezone(timezone.utc).date() - parse_timestamp(value).date()).days)
    if days == 0:
        return "today"
    if days == 1:
        return "yesterday"
    return f"{days} days ago"


def activity_html(value: str | None, label: str) -> str:
    if not value:
        return '<span class="stat" title="Last activity" aria-label="Last activity: unknown">Unknown</span>'
    return (f'<time class="stat" datetime="{escape(value, quote=True)}" title="Last activity" '
            f'aria-label="Last activity: {escape(label)}">{escape(label)}</time>')


def render_items(source: str) -> str:
    """Each H2 starts an item; an optional first four-digit line is its year."""
    chunks = re.split(r"^##[ \t]+", source.strip(), flags=re.MULTILINE)
    if chunks[0].strip() or len(chunks) < 2:
        raise ValueError("notable.md must start with a ## heading for each item")
    items = []
    for chunk in chunks[1:]:
        lines = chunk.splitlines()
        title = lines[0].strip()
        body = "\n".join(lines[1:]).strip()
        if not title:
            raise ValueError("Each item needs a title")
        year = ""
        first, _, rest = body.partition("\n")
        if re.fullmatch(r"\d{4}", first):
            year = f'<time datetime="{first}">{first}</time>'
            body = rest.strip()
        # Content is trusted, repository-authored Markdown, like the HTML template.
        title_html = markdown.markdown(title)
        if not (title_html.startswith("<p>") and title_html.endswith("</p>")):
            raise ValueError(f"Invalid item heading: {title}")
        title_html = title_html[3:-4]
        link = re.search(r'<a href="([^"]+)"', title_html)
        if link:
            host = urlsplit(unescape(link[1])).hostname
            icon = "social-github.png" if host in {"github.com", "www.github.com"} else "globe.svg"
            title_html = f'<img class="project-icon" src="images/{icon}" alt="">' + title_html
        body_html = markdown.markdown(body)
        items.append(
            f'        <li>\n          <p class="project-title">{title_html}{year}</p>\n'
            f'          <div class="description">{body_html}</div>\n        </li>'
        )
    return "\n".join(items)


def render_site(root: Path = ROOT) -> tuple[str, str]:
    source = (root / "notable.md").read_text()
    stats = json.loads((root / "profile-stats.json").read_text())
    as_of = parse_timestamp(stats["updated_at"])
    values = {profile: activity_age(stats.get(f"{profile}_last_activity"), as_of)
              for profile in ("github", "bluesky", "meta")}
    template = (root / "templates/index.html").read_text()
    substitutions = {f"{profile}_activity": activity_html(stats.get(f"{profile}_last_activity"), label)
                     for profile, label in values.items()}
    substitutions["notable_items"] = render_items(source)
    music_html, music_md = render_music(root)
    substitutions["on_rotation"] = music_html
    html = re.sub(r"{{ (\w+) }}", lambda match: substitutions[match[1]], template)
    md = f'''# Penar Musaraj

curiousfish.org / musaraj.com

Engineering manager at [Discourse](https://www.discourse.org).

Based in Montreal.

- [GitHub](https://github.com/pmusaraj) — last activity: {values['github']}
- [Bluesky](https://bsky.app/profile/musaraj.com) — last activity: {values['bluesky']}
- [Discourse Meta](https://meta.discourse.org/u/pmusaraj) — last activity: {values['meta']}

## New & Notable

{re.sub(r'^## ', '### ', source.strip(), flags=re.MULTILINE)}
{music_md}
'''
    return html, md.rstrip() + "\n"


def render_music(root: Path) -> tuple[str, str]:
    path = root / "on-rotation.json"
    if not path.exists():
        return "", ""
    music = json.loads(path.read_text())
    if not music["albums"]:
        return "", ""
    from update_music import public_url
    playlist = public_url(music["playlist_url"])
    cards, lines = [], []
    for album in reversed(music["albums"]):
        url = public_url(album["url"])
        artwork = public_url(album["artwork"], artwork=True)
        title, artist = escape(album["title"]), escape(album["artist"])
        cards.append(f'        <li><a href="{escape(url, quote=True)}" aria-label="{title} — {artist}">'
                     f'<span class="album-artist" aria-hidden="true">{artist}</span>'
                     f'<img src="{escape(artwork, quote=True)}" alt="" width="160" height="160" loading="lazy"></a></li>')
        # Escape remote text so it cannot introduce Markdown links or HTML.
        def md_text(value):
            return re.sub(r'([\\`*_{}\[\]()#!|])', r'\\\1', escape(value).replace("\n", " "))
        lines.append(f'- [{md_text(album["title"])}](<{url}>) — {md_text(album["artist"])}')
    html = ('    <section aria-labelledby="rotation-title">\n'
            '      <div class="rotation-heading"><h2 id="rotation-title">On rotation</h2>'
            f'<a href="{escape(playlist, quote=True)}">Listen on Apple Music ↗</a></div>\n'
            '      <div class="album-strip"><ul class="albums">\n' + '\n'.join(cards) + '\n      </ul></div>\n    </section>')
    md = '\n## On rotation\n\n' + '\n'.join(lines) + f'\n\n[Listen on Apple Music]({playlist})\n'
    return html, md


def render_harta_pages(root: Path = ROOT) -> dict[str, tuple[str, str]]:
    template = (root / "templates/page.html").read_text()
    pages: dict[str, tuple[str, str]] = {}
    for page in HARTA_PAGES:
        body_md = (root / page["source"]).read_text().strip()
        body_html = markdown.markdown(body_md)
        if page["show_screenshots"]:
            imgs = "\n".join(
                f'        <img src="{escape(src, quote=True)}" alt="{escape(alt, quote=True)}" width="600" height="1303">'
                for src, alt in HARTA_SCREENSHOTS
            )
            body_html = f'<div class="screenshots">\n{imgs}\n      </div>\n{body_html}'
        if page["show_icon"]:
            header_html = (
                '      <div class="app-header">\n'
                '        <img class="app-icon" src="/images/harta-icon.png" alt="Harta app icon" width="48" height="48">\n'
                f'        <h1>{escape(page["heading"])}</h1>\n'
                '      </div>\n'
                f'      <p class="intro">{escape(page["intro"])}</p>'
            )
        else:
            header_html = (
                f'      <h1>{escape(page["heading"])}</h1>\n'
                f'      <p class="intro">{escape(page["intro"])}</p>'
            )
        if page["show_app_store_button"]:
            header_html += (
                '\n      <p class="app-actions"><a class="app-store-button" '
                f'href="{escape(HARTA_APP_STORE_URL, quote=True)}">'
                '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.81-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M15.96 6.32c.64-.78 1.08-1.86.96-2.94-.93.04-2.06.62-2.72 1.4-.58.68-1.1 1.79-.96 2.84 1.04.08 2.09-.52 2.72-1.3Z"/></svg>'
                '<span>Download on the App Store</span></a></p>'
            )
        nav_links = []
        for key, href, label in HARTA_NAV:
            current = ' aria-current="page"' if key == page["nav_key"] else ""
            nav_links.append(f'<a href="{href}"{current}>{escape(label)}</a>')
        subnav = '      <nav class="subnav" aria-label="Harta pages">\n        ' + "\n        ".join(nav_links) + "\n      </nav>"
        substitutions = {
            "page_title": escape(page["page_title"]),
            "meta_description": escape(page["meta_description"], quote=True),
            "breadcrumb": page["breadcrumb_html"],
            "header_html": header_html,
            "subnav": subnav,
            "body_html": body_html,
        }
        html = re.sub(r"{{ (\w+) }}", lambda match: substitutions[match[1]], template)
        nav_md = "\n".join(f"- [{label}]({href})" for _, href, label in HARTA_NAV)
        action_md = f"\n\n[Download on the App Store]({HARTA_APP_STORE_URL})" if page["show_app_store_button"] else ""
        md = (
            f'# {page["heading"]}\n\n'
            f'{page["breadcrumb_md"]}\n\n'
            f'{page["intro"]}{action_md}\n\n'
            f'{nav_md}\n\n'
            f'{body_md}\n'
        )
        pages[page["output"]] = (html, md.rstrip() + "\n")
    return pages


def build(root: Path = ROOT) -> None:
    html, md = render_site(root)
    (root / "index.html").write_text(html)
    (root / "index.md").write_text(md)
    if (root / "templates/page.html").exists() and (root / "content/harta").exists():
        for output_dir, (page_html, page_md) in render_harta_pages(root).items():
            target = root / output_dir
            target.mkdir(parents=True, exist_ok=True)
            (target / "index.html").write_text(page_html)
            (target / "index.md").write_text(page_md)


if __name__ == "__main__":
    build()
