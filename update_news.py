#!/usr/bin/env python3
"""Build a static digest from official publishers, with last-good retention.

Publication dates come only from publishers. Failed sources retain their previous
records and success timestamps. Editorial records in news-manual.json take
precedence, including translations, deadlines and independently verified dates.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone, date
from email.utils import parsedate_to_datetime
import hashlib
import html
from html.parser import HTMLParser
from http.cookiejar import CookieJar
import json
from pathlib import Path
import re
import shutil
import sys
import unicodedata
from urllib.parse import urljoin, urlsplit, urlunsplit, parse_qsl, urlencode
from urllib.request import build_opener, HTTPCookieProcessor, Request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
UTC = timezone.utc
CATEGORIES = {"university", "mesrs", "conferences", "ai", "science", "funding"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
SKIP = {"script", "style", "noscript", "svg", "template"}


@dataclass
class Node:
    tag: str
    attrs: dict = field(default_factory=dict)
    children: list = field(default_factory=list)
    parent: object = None

    def has_class(self, name):
        return name in self.attrs.get("class", "").split()

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def find(self, predicate):
        return next((node for node in self.walk() if predicate(node)), None)

    def text(self):
        if self.tag in SKIP:
            return ""
        return " ".join(child.text() if isinstance(child, Node) else child for child in self.children)


class Document(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.root = Node("document")
        self.stack = [self.root]
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), parent=self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def clean_text(value):
    return " ".join(html.unescape(Document(str(value or "")).root.text()).split())


def excerpt(value, max_words=24, max_chars=190):
    text = clean_text(value)
    short = " ".join(text.split()[:max_words])
    if len(short) > max_chars:
        short = short[:max_chars].rsplit(" ", 1)[0]
    return short.rstrip(" .…") + ("…" if len(short) < len(text) else "")


def folded(value):
    return "".join(c for c in unicodedata.normalize("NFKD", value.casefold()) if not unicodedata.combining(c))


def parse_date(value):
    """Return a publisher date, or None; never substitute the retrieval date."""
    text = clean_text(value)
    match = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", text)
    if match:
        try:
            return date.fromisoformat(match.group(1)).isoformat()
        except ValueError:
            return None
    try:
        return parsedate_to_datetime(text).date().isoformat()
    except (ValueError, TypeError, OverflowError):
        pass
    month_names = ["janvier january jan جانفي يناير", "fevrier february feb فيفري فبراير", "mars march mar مارس", "avril april apr افريل ابريل", "mai may ماي مايو", "juin june jun جوان يونيو", "juillet july jul جويلية يوليو", "aout august aug اوت اغسطس", "septembre september sep sept سبتمبر", "octobre october oct اكتوبر", "novembre november nov نوفمبر", "decembre december dec ديسمبر"]
    text = folded(text)
    for number, names in enumerate(month_names, 1):
        months = "(?:" + "|".join(names.split()) + ")"
        match = re.search(r"\b(\d{1,2})\s+" + months + r"\s*,?\s*(\d{4})\b", text)
        if not match:
            match = re.search(r"\b" + months + r"\s+(\d{1,2})\s*,?\s*(\d{4})\b", text)
        if match:
            try:
                return date(int(match.group(2)), number, int(match.group(1))).isoformat()
            except ValueError:
                return None
    return None


def safe_url(value, base="", hosts=None):
    if not isinstance(value, str) or not value or re.search(r"[\x00-\x20\x7f]", value):
        return None
    try:
        parts = urlsplit(urljoin(base, value))
        host = (parts.hostname or "").lower()
        if parts.scheme not in {"https", "http"} or not host or parts.username or parts.password or parts.port not in {None, 80, 443}:
            return None
        if hosts and host not in hosts:
            return None
        if host.startswith(("dspace.", "progres.")):
            return None
        query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid"}]
        return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path.rstrip("/") or "/", urlencode(query), ""))
    except ValueError:
        return None


def parse_deadline(value):
    """Accept only a full date next to an explicit application deadline label.

    A programme year, event date or an undated day/month is not a deadline. Do
    not infer a missing year from the publication or retrieval date.
    """
    text = clean_text(value)
    labels = r"(?:date\s+limite(?:\s+(?:de|pour|des?)\s+[^:;.]{1,55})?|dernier\s+d[ée]lai|deadline|jusqu['’]au|آخر\s+(?:أجل|اجل|موعد)|(?:إلى|الى)\s+غاية|لغاية|في\s+أجل\s+أقصاه)"
    dates = r"(?:\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4}|\d{1,2}\s+[A-Za-zÀ-ÿ\u0600-\u06ff]+\s+\d{4}|[A-Za-z]+\s+\d{1,2},?\s+\d{4})"
    found = set()
    for match in re.finditer(labels + r"\s*(?::|est\s+fix[ée]e?\s+(?:au|le)|est|is|le|au)?\s*(" + dates + r")\b", text, re.I):
        value = match.group(1)
        if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", value):
            day, month, year = map(int, value.split("/"))
            try:
                found.add(date(year, month, day).isoformat())
            except ValueError:
                continue
        result = parse_date(value)
        if result:
            found.add(result)
    return found.pop() if len(found) == 1 else None


def text_variant(value):
    return " ".join(str(v) for v in value.values()) if isinstance(value, dict) else str(value or "")


def categories_for(title, summary, defaults):
    text = folded(text_variant(title) + " " + text_variant(summary))
    categories = list(defaults)
    patterns = {
        "funding": r"bourse|scholarship|\bfunding\b|\bgrants?\b|منح|تمويل|erasmus.*appel a candidatures|appel a candidatures.*erasmus",
        "conferences": r"conference|colloque|workshop|seminar|seminaire|atelier|symposium|ملتقى|ندوة|ورشة",
        "ai": r"intelligence artificielle|artificial intelligence|machine learning|\bai\b|الذكاء الاصطناعي",
    }
    for category, pattern in patterns.items():
        if re.search(pattern, text) and category not in categories:
            categories.append(category)
    return [c for c in categories if c in CATEGORIES]


def source_item(source, title, summary, url, published, **extras):
    url = safe_url(url, source["url"], source.get("hosts"))
    title = clean_text(title)
    if not url or len(title) < 5 or re.match(r"^(browsing|index of|login|connexion|webgrh|page not found)\b", title, re.I):
        return None
    summary = excerpt(summary)
    return {
        "id": hashlib.sha256(url.encode()).hexdigest()[:16], "title": title,
        "summary": summary, "summary_kind": "publisher_excerpt" if summary else "not_provided",
        "url": url, "source": source["name"], "source_id": source["id"],
        "published_at": parse_date(published),
        "categories": categories_for(title, summary, source.get("categories", [])),
        "language": source.get("language", "en"), **extras,
    }


def parse_rss(markup, source):
    if re.search(r"<!DOCTYPE|<!ENTITY", markup, re.I):
        raise ValueError("DTD/entity declarations are not accepted")
    # NASA's advertised feed has adjacent xmlns attributes. Repair only the root.
    markup = re.sub(r"<rss\b[^>]*>", lambda m: re.sub(r'(?<=[\"\'])xmlns:', ' xmlns:', m.group(0)), markup, count=1)
    root = ET.fromstring(markup)
    local = lambda tag: tag.rsplit("}", 1)[-1]
    if local(root.tag) not in {"rss", "feed", "RDF"}:
        raise ValueError("The source did not return an RSS or Atom document")
    items = []
    for entry in root.iter():
        if local(entry.tag) not in {"item", "entry"}:
            continue
        fields = {local(child.tag): child for child in entry}
        def value(key):
            node = fields.get(key)
            return "" if node is None else "".join(node.itertext())
        link = value("link")
        if not link:
            link = next((n.get("href", "") for n in entry if local(n.tag) == "link" and n.get("rel", "alternate") == "alternate"), "")
        description = value("description") or value("summary")
        description = re.sub(r"<p>\s*The post\b.*?appeared first on.*?</p>", "", description, flags=re.I | re.S)
        item = source_item(source, value("title"), description, link, value("pubDate") or value("published") or value("date"))
        if item:
            items.append(item)
    return items


def parse_university(markup, source):
    document = Document(markup).root
    cards = [n for n in document.walk() if n.has_class("re_card")]
    if not cards:
        raise ValueError("University listing structure was not found")
    items = []
    for card in cards:
        title = card.find(lambda n: n.has_class("card_title_ubbat"))
        link = title.parent if title else None
        if not link or link.tag != "a":
            continue
        url = safe_url(link.attrs.get("href"), source["url"], source.get("hosts"))
        if not url or not re.search(source["article_path"], urlsplit(url).path):
            continue
        stamp = card.find(lambda n: n.has_class("re_card_info_d"))
        body = card.find(lambda n: n.has_class("re_card_body")) or card
        summary = body.find(lambda n: n.tag == "p")
        badge = card.find(lambda n: n.has_class("badge_date"))
        extra = {}
        if badge and parse_date(badge.text()):
            extra["event_start"] = parse_date(badge.text())
        item = source_item(source, title.text(), summary.text() if summary else "", url, stamp.text() if stamp else None, **extra)
        if item:
            items.append(item)
    return items


def parse_mesrs(markup, source):
    cards = [n for n in Document(markup).root.walk() if n.tag == "article" and n.has_class("eael-grid-post")]
    if not cards:
        raise ValueError("MESRS article listing structure was not found")
    items = []
    for card in cards:
        link = card.find(lambda n: n.tag == "a" and n.has_class("eael-grid-post-link"))
        if not link:
            continue
        url = safe_url(link.attrs.get("href"), source["url"], source.get("hosts"))
        if not url or not re.search(r"/fr/\d{4}/\d{2}/[^/]+$", urlsplit(url).path):
            continue
        stamp = card.find(lambda n: n.tag == "time")
        summary = card.find(lambda n: n.has_class("eael-grid-post-excerpt"))
        title = clean_text(link.text() or link.attrs.get("title", ""))
        summary_text = clean_text(summary.text()) if summary else ""
        summary_text = re.sub(r"^Actualités\s*|\s*Lire plus\s*$", "", summary_text, flags=re.I)
        if summary_text.startswith(title):
            summary_text = summary_text[len(title):].strip()
        item = source_item(source, title, summary_text, url, stamp.attrs.get("datetime", stamp.text()) if stamp else None)
        if item:
            items.append(item)
    return items


def eligible(item, source, today):
    if item.get("published_at"):
        published = date.fromisoformat(item["published_at"])
        if published > today or (today - published).days > source.get("max_age_days", 120):
            return False
    text = folded(text_variant(item["title"]) + " " + text_variant(item.get("summary")))
    if source.get("exclude") and re.search(source["exclude"], text, re.I):
        return False
    if source.get("include") and not re.search(source["include"], text, re.I):
        return False
    return True


class Fetcher:
    def __init__(self):
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))

    def get(self, url):
        if not safe_url(url):
            raise ValueError("Unsafe source URL")
        request = Request(url, headers={"User-Agent": "LMRiSE-ScienceWatch/2.0 (academic news digest)", "Accept": "application/rss+xml, application/atom+xml, text/html, application/xml"})
        with self.opener.open(request, timeout=20) as response:
            data = response.read(3_000_001)
            if len(data) > 3_000_000:
                raise ValueError("Source response exceeds 3 MB")
            return data.decode(response.headers.get_content_charset() or "utf-8", errors="replace")


def retrieve_source(source, today):
    fetcher = Fetcher()
    if source.get("language_url"):
        fetcher.get(source["language_url"])
    markup = fetcher.get(source["url"])
    parser = {"rss": parse_rss, "university": parse_university, "mesrs": parse_mesrs}[source["parser"]]
    items = [item for item in parser(markup, source) if eligible(item, source, today)]
    items.sort(key=lambda item: item.get("published_at") or "", reverse=True)
    items = items[:source.get("max_items", 6)]
    if source.get("article_details"):
        for item in items:
            try:
                detail = Document(fetcher.get(item["url"])).root
                title = detail.find(lambda n: n.has_class("post_title"))
                body = detail.find(lambda n: n.has_class("post_description"))
                if title and clean_text(title.text()):
                    item["title"] = clean_text(title.text())
                if body and clean_text(body.text()):
                    item["summary"] = excerpt(body.text())
                    item["summary_kind"] = "publisher_excerpt"
                item["categories"] = categories_for(item["title"], item["summary"], source["categories"])
                if "funding" in item["categories"] and body:
                    deadline = parse_deadline(body.text())
                    if deadline:
                        item["deadline"] = deadline
                        item["deadline_source"] = "publisher_text"
            except Exception as exc:
                print(f"  Detail unavailable for {source['id']}: {type(exc).__name__}", file=sys.stderr)
    for item in items:
        if "funding" in item["categories"] and not item.get("deadline"):
            item["availability"] = "unverified"
    # Full detail titles can reveal excluded subjects hidden by listing truncation.
    return [item for item in items if eligible(item, source, today)]


def normalize_curated(records, today):
    items = []
    for record in records:
        item = dict(record)
        url = safe_url(item.get("url"))
        if not url or not item.get("title") or not item.get("source_id"):
            raise ValueError("A curated item is missing its title, source_id or a safe source URL")
        if not item.get("categories") or set(item["categories"]) - CATEGORIES:
            raise ValueError(f"Invalid categories on curated item: {item.get('id')}")
        item["published_at"] = parse_date(item.get("published_at"))
        if item["published_at"] and date.fromisoformat(item["published_at"]) > today:
            continue
        item.update(url=url, curated=True)
        item.setdefault("id", hashlib.sha256(url.encode()).hexdigest()[:16])
        items.append(item)
    return items


def assemble_news(config, previous, curated, now=None, retrieve=retrieve_source):
    now = now or datetime.now(UTC)
    today = now.date()
    stamp = now.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    previous = previous if previous.get("schema_version") == 2 else {}
    source_list = config["sources"]
    old_sources = {s["id"]: s for s in previous.get("sources", [])}
    automated = [s for s in source_list if s["parser"] != "curated"]

    def attempt(source):
        try:
            return source["id"], retrieve(source, today), None
        except Exception as exc:
            return source["id"], [], f"{type(exc).__name__}: {exc}"[:220]

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = {sid: (items, error) for sid, items, error in pool.map(attempt, automated)}
    states, automatic_items, succeeded = [], [], 0
    for source in source_list:
        sid = source["id"]
        state = {"id": sid, "name": source["name"], "url": source["url"], "last_success_at": old_sources.get(sid, {}).get("last_success_at")}
        if source["parser"] == "curated":
            state.update(status="curated", last_checked=None, last_success_at=None)
        else:
            items, error = results[sid]
            state["last_checked"] = stamp
            if error:
                state.update(status="error", error=error)
                items = [i for i in previous.get("items", []) if i.get("source_id") == sid and not i.get("curated")]
            else:
                succeeded += 1
                state.update(status="ok" if items else "empty", last_success_at=stamp)
            automatic_items.extend(items)
            state["count"] = len(items)
        states.append(state)
    editorial = normalize_curated(curated, today)
    aliases = {safe_url(alias) for item in editorial for alias in item.get("aliases", [])}
    merged = {safe_url(item["url"]): item for item in automatic_items if safe_url(item.get("url")) not in aliases}
    merged.update({item["url"]: item for item in editorial})
    items = sorted(merged.values(), key=lambda i: (i.get("published_at") or "", bool(i.get("curated"))), reverse=True)
    data = {"schema_version": 2, "generated_at": stamp, "last_success_at": stamp if succeeded else previous.get("last_success_at"), "sources": states, "items": items}
    return data, succeeded, len(automated)


def read_json(path, fallback):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else fallback


def write_data(folder, data):
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    script = "window.LMRISE_NEWS = " + payload.rstrip().replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029") + ";\n"
    for name, content in [("news.json", payload), ("news-data.js", script)]:
        temporary = folder / (name + ".tmp")
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(folder / name)


def stage_site(destination):
    """Copy only public website content, never scripts, test data or build inputs."""
    destination = destination.resolve()
    if destination != ROOT / "_site":
        raise ValueError("Use the project's _site directory for staging")
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir()
    extensions = {".html", ".css", ".js", ".json", ".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif", ".ico", ".avif", ".woff", ".woff2", ".ttf", ".pdf", ".mp4"}
    private_names = {"sources.json", "news-manual.json", "package.json", "package-lock.json", "tsconfig.json"}
    excluded_dirs = {"tests", "node_modules", "__pycache__", "inputs", "outputs", destination.name}
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        if not path.is_file() or path.is_symlink() or any(part.startswith(".") or part in excluded_dirs for part in relative.parts[:-1]):
            continue
        if path.name in private_names or path.name.startswith("."):
            continue
        if path.suffix.lower() not in extensions and path.name not in {"CNAME", "robots.txt"}:
            continue
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    if not (destination / "index.html").exists():
        raise ValueError("Staged website is missing index.html")
    (destination / ".nojekyll").touch()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, help="Stage public files only; do not fetch news")
    parser.add_argument("--data-dir", type=Path, default=ROOT, help="Directory containing the news configuration and output")
    args = parser.parse_args()
    if args.stage:
        stage_site(args.stage)
        print(f"Staged public website in {args.stage}")
        return 0
    folder = args.data_dir
    config = read_json(folder / "sources.json", {})
    manual = read_json(folder / "news-manual.json", {"items": []})
    data, succeeded, total = assemble_news(config, read_json(folder / "news.json", {}), manual["items"])
    write_data(folder, data)
    for source in data["sources"]:
        print(f"{source['id']}: {source['status']} ({source.get('count', 0)} fetched/retained items)" + (f" — {source['error']}" if source.get("error") else ""))
    print(f"{len(data['items'])} unique items; {succeeded}/{total} automated sources checked successfully")
    if total and not succeeded:
        print("All automatic sources failed. Previous successful records and timestamps were retained.", file=sys.stderr)
        return 1
    return 0 if data["items"] else 1


if __name__ == "__main__":
    sys.exit(main())
