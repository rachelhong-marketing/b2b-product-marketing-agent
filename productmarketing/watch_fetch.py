"""Competitor watch, step 1: read public pages. A site's robots.txt is respected, requests are slow, nothing behind a login is touched.
Two modes: a folder of saved pages (the sample data and the tests), or live public pages."""
import csv
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib import robotparser
from urllib.parse import urljoin

from .util import slug

UA = "productmarketing-watch/0.1 (reads public pages only)"
UA_TOKEN = "productmarketing-watch"
KINDS = ("home", "product", "pricing", "customers", "blog")


def load_sites(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh)]
    out = []
    for r in rows:
        pages = []
        for item in r.get("pages", "").split(";"):
            if ":" in item:
                kind, p = item.split(":", 1)
                pages.append((kind.strip(), p.strip()))
        out.append({"name": r["name"], "base_url": r["base_url"].rstrip("/") + "/", "pages": pages, "feed": r.get("feed", ""), "notes": r.get("notes", "")})
    return out


def _robots(text):
    rp = robotparser.RobotFileParser()
    rp.parse((text or "").splitlines())
    return rp


def _local(folder, path):
    rel = path.lstrip("/") or "index.html"
    if rel.endswith("/"):
        rel += "index.html"
    f = Path(folder) / rel
    return f.read_text(encoding="utf-8") if f.is_file() else None


def fetch_folder(site, root):
    """Read a saved copy of the site from root/<site-slug>/."""
    folder = Path(root) / slug(site["name"])
    rp = _robots(_local(folder, "/robots.txt"))
    pages = []
    for kind, path in site["pages"]:
        url = urljoin(site["base_url"], path.lstrip("/"))
        if not rp.can_fetch(UA_TOKEN, url):
            pages.append({"kind": kind, "url": url, "status": "blocked", "html": ""})
            continue
        html = _local(folder, path)
        pages.append({"kind": kind, "url": url, "status": "ok" if html else "missing", "html": html or ""})
    feed = _local(folder, site["feed"]) if site["feed"] and rp.can_fetch(UA_TOKEN, urljoin(site["base_url"], site["feed"].lstrip("/"))) else None
    return {"site": site, "pages": pages, "feed": feed}


def _get(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, ValueError, OSError):
        return None, None


def fetch_live(site, delay=3.0):
    """Fetch the listed public pages slowly, only where robots.txt allows it."""
    code, text = _get(urljoin(site["base_url"], "robots.txt"))
    rp = _robots(text if code == 200 else "")
    pages = []
    for kind, path in site["pages"]:
        url = urljoin(site["base_url"], path.lstrip("/"))
        if not rp.can_fetch(UA_TOKEN, url):
            pages.append({"kind": kind, "url": url, "status": "blocked", "html": ""})
            continue
        code, html = _get(url)
        pages.append({"kind": kind, "url": url, "status": "ok" if code == 200 and html else ("missing" if code == 404 else "failed"), "html": html or ""})
        time.sleep(delay)
    feed = None
    from .watch_extract import feed_link
    found = next((feed_link(pg["html"]) for pg in pages if pg["html"] and feed_link(pg["html"])), None)
    feed_path = site["feed"] or found
    if feed_path:
        furl = urljoin(site["base_url"], feed_path)
        if rp.can_fetch(UA_TOKEN, furl):
            code, feed = _get(furl)
            feed = feed if code == 200 else None
            time.sleep(delay)
    return {"site": site, "pages": pages, "feed": feed}
