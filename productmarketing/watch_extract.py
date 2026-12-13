"""Competitor watch, step 2: pull the things a product marketer reads a page for: headlines, claims, calls to action, proof, pricing, audience."""
import re
from datetime import date, datetime
from html import unescape
from html.parser import HTMLParser
from xml.etree import ElementTree

SKIP = {"script", "style", "noscript", "svg"}
CLAIM_RE = re.compile(r"(\d|\bno[- ]code\b|\bonly\b|\bfirst\b|\bleading\b|\bfastest\b|\bbest\b|#1|\bno[- ]code\b|\bin (minutes|days|hours|seconds|weeks)\b|\btrusted by\b|\bguarantee)", re.I)
CTA_RE = re.compile(r"^(book|request|get|start|try|contact|see|watch|download|talk|schedule|join|subscribe|sign up|buy|take|read the)\b", re.I)
BADGES = ["G2", "Gartner", "Forrester", "Capterra", "TrustRadius", "SOC 2", "ISO 27001", "HIPAA", "GDPR", "High Performer", "Leader", "award"]
PRICE_RE = re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?(?:\s?(?:/|per)\s?(?:month|mo|year|yr|user|record|seat))?", re.I)
CONTACT_RE = re.compile(r"contact sales|request (?:a )?(?:quote|pricing)|get a quote|talk to sales|custom pricing", re.I)
FREE_RE = re.compile(r"free (?:trial|plan|forever|tier)|freemium", re.I)
AUDIENCE_RE = re.compile(r"\bfor ((?:[a-z-]+ ){0,3}(?:teams|leaders|marketers|analysts|managers|companies|enterprises|banks|insurers|retailers|admins|engineers|operations))\b", re.I)
STOP = set("a an the and or of to in on for with your you our we is are be by at as it its this that from into more all can will not no new how what why who get one every than their them they us per month monthly year mo".split())


class _P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""; self.meta = ""; self.h = []; self.links = []; self.texts = []; self.alts = []; self.times = []
        self._stack = []; self._buf = []; self._skip = 0; self._href = None; self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP:
            self._skip += 1
        if tag == "title":
            self._in_title = True
        if tag == "meta" and a.get("name", "").lower() == "description":
            self.meta = (a.get("content") or "").strip()
        if tag == "img" and a.get("alt"):
            self.alts.append(a["alt"].strip())
        if tag == "time" and a.get("datetime"):
            self.times.append(a["datetime"])
        if tag in ("h1", "h2", "h3", "p", "li", "a", "button"):
            self._stack.append((tag, a.get("href")))
            self._buf = []

    def handle_endtag(self, tag):
        if tag in SKIP and self._skip:
            self._skip -= 1
        if tag == "title":
            self._in_title = False
        if self._stack and self._stack[-1][0] == tag:
            t, href = self._stack.pop()
            text = " ".join("".join(self._buf).split())
            if text:
                if t in ("h1", "h2", "h3"):
                    self.h.append((t, text))
                elif t in ("a", "button"):
                    self.links.append((text, href))
                else:
                    self.texts.append(text)
            self._buf = []

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif not self._skip:
            self._buf.append(data)


def parse(html):
    p = _P()
    p.feed(html or "")
    words = len(" ".join(p.texts + [t for _, t in p.h]).split())
    return {"title": " ".join(p.title.split()), "meta": p.meta, "headings": p.h, "links": p.links, "texts": p.texts, "alts": p.alts, "times": p.times, "words": words}


def sentences(texts):
    out = []
    for t in texts:
        for s in re.split(r"(?<=[.!?])\s+", t):
            s = s.strip()
            if 18 <= len(s) <= 220:
                out.append(s)
    return out


def claims(parsed):
    seen, out = set(), []
    pool = [t for _, t in parsed["headings"]] + sentences(parsed["texts"])
    for s in pool:
        if len(s.split()) < 4:
            continue
        key = s.lower().rstrip(".")
        if key not in seen and CLAIM_RE.search(s):
            seen.add(key)
            out.append(s)
    return out


def ctas(parsed):
    out, seen = [], set()
    for text, _ in parsed["links"]:
        if len(text) <= 40 and CTA_RE.match(text) and text.lower() not in seen:
            seen.add(text.lower())
            out.append(text)
    return out


def badges(parsed):
    blob = " ".join([parsed["title"], parsed["meta"]] + parsed["texts"] + [t for _, t in parsed["headings"]] + parsed["alts"])
    return [b for b in BADGES if re.search(r"(?<![A-Za-z])" + re.escape(b) + r"(?![A-Za-z])", blob, re.I if b == "award" else 0)]


def pricing(parsed):
    blob = " ".join(parsed["texts"] + [t for _, t in parsed["headings"]])
    prices = [" ".join(m.split()) for m in PRICE_RE.findall(blob)]
    return {"published": bool(prices), "prices": prices[:6], "contact_sales": bool(CONTACT_RE.search(blob)), "free_option": bool(FREE_RE.search(blob))}


def audience(parsed):
    blob = " | ".join([parsed["title"], parsed["meta"]] + [t for _, t in parsed["headings"][:6]])
    return sorted({m.group(1).lower() for m in AUDIENCE_RE.finditer(blob)})


NOT_CUSTOMERS = {"facebook", "instagram", "youtube", "linkedin", "twitter", "x", "tiktok", "github", "slack", "google", "apple", "microsoft", "salesforce", "gartner", "forrester", "g2", "capterra", "trustradius", "idc"}
STORY_WORDS = re.compile(r"\b(replaces?|scales?|how|why|story|case study|dashboard|report|platform|award|badge|quadrant|reduces?|saves?|cuts?|improves?|with|using|from|to)\b", re.I)


def customers(parsed, own=""):
    """Names from logo alt text. Short names only: a long phrase is a headline, not a customer. Social icons and the site's own name are dropped."""
    names = []
    for a in parsed["alts"]:
        n = re.sub(r"(?i)\b(logo|customer|image|icon)\b", "", a).strip(" -:")
        if not n or len(n.split()) > 4 or STORY_WORDS.search(n) or n.lower() in NOT_CUSTOMERS:
            continue
        if own and own.lower().split()[0] in n.lower():
            continue
        names.append(n)
    return sorted(set(names))


def feed_link(html):
    m = re.search(r"<link[^>]+type=[\"']application/(?:rss|atom)\+xml[\"'][^>]*>", html or "", re.I)
    h = re.search(r"href=[\"']([^\"']+)", m.group(0)) if m else None
    return h.group(1) if h else None


def terms(parsed, extra=()):
    """Words and two-word phrases from titles, headings and claims. Used to compare how competitors talk."""
    blob = " ".join([parsed["title"], parsed["meta"]] + [t for _, t in parsed["headings"]] + list(extra)).lower()
    toks = [w for w in re.findall(r"[a-z][a-z0-9-]+", blob) if w not in STOP and len(w) > 2]
    out = set(toks)
    out |= {a + " " + b for a, b in zip(toks, toks[1:])}
    return out


def _date(s):
    for f in ("%Y-%m-%d", "%a, %d %b %Y"):
        try:
            return datetime.strptime(s.strip()[:16 if f.startswith("%a") else 10], f).date()
        except ValueError:
            continue
    return None


def posts(feed_xml, blog_parsed, as_of):
    """Blog cadence from an RSS feed, or from <time> tags on the blog page."""
    items = []
    if feed_xml:
        try:
            root = ElementTree.fromstring(feed_xml)
            for it in root.iter("item"):
                items.append((_date(it.findtext("pubDate") or ""), unescape(it.findtext("title") or "").strip()))
        except ElementTree.ParseError:
            pass
    if not items and blog_parsed:
        titles = [t for lvl, t in blog_parsed["headings"] if lvl in ("h2", "h3")]
        for d, t in zip(blog_parsed["times"], titles):
            items.append((_date(d), t))
    items = [(d, t) for d, t in items if d]
    items.sort(key=lambda x: x[0], reverse=True)
    recent = [1 for d, _ in items if 0 <= (as_of - d).days <= 90]
    return {"count_90d": len(recent), "latest": [{"date": d.isoformat(), "title": t} for d, t in items[:5]], "known": len(items)}
