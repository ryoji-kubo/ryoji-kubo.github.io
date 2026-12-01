#!/usr/bin/env python3
"""Small offline smoke check for the static website; standard library only."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import sys
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1] / "site"
ORIGIN = "https://ryojikubo.com"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids = set()
        self.refs = []
        self.errors = []
        self.h1_count = 0
        self.lang = ""
        self.viewport = ""
        self.description = ""
        self.title = ""
        self.in_title = False
        self.in_head = False
        self.canonicals = []
        self.open_graph = {}

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if "id" in attrs:
            value = attrs["id"]
            if not value or value in self.ids:
                self.errors.append("Empty or duplicate ID: {!r}".format(value))
            self.ids.add(value)
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "head":
            self.in_head = True
        if tag == "h1":
            self.h1_count += 1
        if tag == "title":
            self.in_title = self.in_head
        if tag == "link" and "canonical" in attrs.get("rel", "").split():
            self.canonicals.append(attrs.get("href", ""))
        if tag == "meta":
            if attrs.get("name") == "viewport":
                self.viewport = attrs.get("content", "")
            if attrs.get("name") == "description":
                self.description = attrs.get("content", "")
            prop = attrs.get("property", "")
            if prop.startswith("og:"):
                if prop in self.open_graph:
                    self.errors.append("Duplicate Open Graph property: " + prop)
                self.open_graph[prop] = attrs.get("content", "")
                if prop == "og:image":
                    self.refs.append(attrs.get("content", ""))
        if tag == "img" and "alt" not in attrs:
            self.errors.append("Image missing alt attribute")
        if "data-draft" in attrs:
            self.errors.append("Unresolved data-draft marker")
        for attribute in ("href", "src"):
            if attribute in attrs:
                self.refs.append(attrs[attribute] or "")

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "head":
            self.in_head = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def main():
    pages = {}
    for path in sorted(ROOT.rglob("*.html")):
        page = Page(path)
        source = path.read_text(encoding="utf-8")
        page.feed(source)
        page.close()
        if not source.lstrip().lower().startswith("<!doctype html>"):
            page.errors.append("Missing HTML5 doctype")
        if not page.lang:
            page.errors.append("Missing document language")
        if not page.title.strip() or not page.description:
            page.errors.append("Missing title or description")
        if "width=device-width" not in (page.viewport or ""):
            page.errors.append("Missing responsive viewport")
        if page.h1_count != 1:
            page.errors.append("Expected exactly one h1")
        relative = path.relative_to(ROOT).as_posix()
        canonical = ORIGIN + ("/" if relative == "index.html" else "/" + relative)
        if page.canonicals != [canonical]:
            page.errors.append("Expected one canonical URL: " + canonical)
        for prop, value in (("og:url", canonical), ("og:type", "website"),
                            ("og:title", page.title.strip()),
                            ("og:description", page.description)):
            if page.open_graph.get(prop) != value:
                page.errors.append("Missing or mismatched " + prop)
        if not page.open_graph.get("og:image", "").startswith(ORIGIN + "/"):
            page.errors.append("Expected a local HTTPS Open Graph image")
        if not page.open_graph.get("og:image:alt"):
            page.errors.append("Missing Open Graph image description")
        pages[path.resolve()] = page

    if (ROOT / "index.html").resolve() not in pages:
        print("FAIL: site/index.html is missing")
        return 1

    for page in pages.values():
        for reference in page.refs:
            if not reference.strip() or reference == "#":
                page.errors.append("Empty/placeholder link or asset reference")
                continue
            try:
                url = urlsplit(reference)
            except ValueError:
                page.errors.append("Invalid URL: " + reference)
                continue
            same_site = url.netloc == urlsplit(ORIGIN).netloc
            if not same_site and (url.scheme in ("https", "http", "mailto", "tel") or url.netloc):
                continue
            if url.scheme and not same_site:
                page.errors.append("Unexpected URL scheme: " + reference)
                continue
            if url.path.startswith("/"):
                target = ROOT / unquote(url.path).lstrip("/")
            elif url.path:
                target = page.path.parent / unquote(url.path)
            else:
                target = page.path
            target = target.resolve()
            try:
                target.relative_to(ROOT)
            except ValueError:
                page.errors.append("Reference leaves site/: " + reference)
                continue
            if target.is_dir():
                target /= "index.html"
            if not target.is_file():
                page.errors.append("Missing local file: " + reference)
            elif url.fragment and target in pages:
                if unquote(url.fragment) not in pages[target].ids:
                    page.errors.append("Missing local fragment: " + reference)

    failures = 0
    try:
        sitemap = ET.parse(ROOT / "sitemap.xml")
        ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
        locations = [node.text for node in sitemap.findall(ns + "url/" + ns + "loc")]
        expected = [url for page in pages.values() for url in page.canonicals]
        if sitemap.getroot().tag != ns + "urlset" or sorted(locations) != sorted(expected):
            raise ValueError("URLs must list each page's canonical exactly once")
    except (OSError, ET.ParseError, ValueError, TypeError) as error:
        print("FAIL sitemap.xml: " + str(error))
        failures += 1
    try:
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8").splitlines()
        if "Sitemap: " + ORIGIN + "/sitemap.xml" not in robots:
            raise ValueError("Missing canonical sitemap reference")
    except (OSError, ValueError) as error:
        print("FAIL robots.txt: " + str(error))
        failures += 1
    for page in pages.values():
        for error in page.errors:
            print("FAIL {}: {}".format(page.path.relative_to(ROOT), error))
            failures += 1
    if failures:
        return 1
    print("PASS: {} HTML page(s); local references, metadata, sitemap, and robots checks.".format(len(pages)))
    print("External URLs and visual accessibility require separate review.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
