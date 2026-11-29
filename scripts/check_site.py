"""Check links and assets for the report and archive under a Pages project path."""
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import parse_qs, unquote, urlsplit

SITE = Path(__file__).resolve().parents[1] / "site"
PAGES = ("index.html", "archive/index.html")
RESOURCE_ATTRIBUTES = {"href", "src", "data-lazy", "data-full", "data-src"}
ARCHIVE_TABS = {"overview", "past", "archive", "outlook", "method", "sources"}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        for name, value in attributes:
            if name == "id":
                self.ids.add(value)
            if name in RESOURCE_ATTRIBUTES and value:
                self.links.append(value)


pages = {}
for name in PAGES:
    path = SITE / name
    pages[path] = Page(path.read_text(encoding="utf-8"))

errors = []
local_links = 0
for path, page in pages.items():
    for value in page.links:
        url = urlsplit(value)
        if url.scheme or url.netloc:
            continue
        if url.path.startswith("/"):
            errors.append(f"{path.name}: use a project-relative path: {value}")
            continue
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        if target.is_dir():
            target = target / "index.html"
        local_links += 1
        if not target.is_relative_to(SITE) or not target.is_file():
            errors.append(f"{path.relative_to(SITE)}: missing local file {value}")
            continue
        if target not in pages:
            continue
        fragment = unquote(url.fragment)
        router_link = target == SITE / "archive/index.html" and fragment in ARCHIVE_TABS
        if fragment and fragment not in pages[target].ids and not router_link:
            errors.append(f"{path.relative_to(SITE)}: missing fragment {value}")
        for section in parse_qs(url.query).get("section", []):
            if section not in pages[target].ids:
                errors.append(f"{path.relative_to(SITE)}: missing archive section {value}")

for stylesheet in SITE.rglob("*.css"):
    for reference in re.findall(r"url\(\s*['\"]?([^'\")]+)", stylesheet.read_text(encoding="utf-8")):
        url = urlsplit(reference.strip())
        if url.scheme or url.netloc or not url.path:
            continue
        asset = (stylesheet.parent / unquote(url.path)).resolve()
        if url.path.startswith("/") or not asset.is_relative_to(SITE) or not asset.is_file():
            errors.append(f"{stylesheet.relative_to(SITE)}: invalid local asset {reference}")

main_links = pages[SITE / "index.html"].links
archive_links = pages[SITE / "archive/index.html"].links
if not any(urlsplit(link).path == "archive/index.html" for link in main_links):
    errors.append("index.html: missing link to archive/index.html")
if "../index.html" not in archive_links:
    errors.append("archive/index.html: missing return link to the report")

if errors:
    raise SystemExit("\n".join(errors))
print(f"Verified report, archive, and {local_links} local links or assets.")
