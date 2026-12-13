"""Competitor watch: read what competitors publish, compare it with the last look and with your own claims, and draft rows for market/competitors.csv.
Everything it writes is a draft for a person to confirm. It reads public pages only and never states what a competitor is good at."""
import csv
import json
import math
from datetime import date
from pathlib import Path

from . import watch_extract as X
from . import watch_fetch as F
from .util import read_csv_rows, slug

SOCIAL_COLS = ["competitor", "date", "channel", "topic", "claim_or_offer", "link"]
LOOKUPS = [("LinkedIn company page", "search the company name on LinkedIn, open the Posts tab"),
           ("LinkedIn Ad Library", "https://www.linkedin.com/ad-library/ (search by company)"),
           ("Google Ads Transparency Center", "https://adstransparency.google.com/ (search by company or domain)"),
           ("Meta Ad Library", "https://www.facebook.com/ads/library/ (search by company)"),
           ("YouTube channel", "open the channel's Videos tab, newest first"),
           ("Review sites", "G2, Capterra or TrustRadius pages for the product: recent reviews and the tags buyers use")]


def collect(fetched, as_of):
    """fetched: list from fetch_folder or fetch_live. Returns the snapshot."""
    comps = {}
    for f in fetched:
        site = f["site"]; name = site["name"]
        pages, headlines, all_claims, all_ctas, all_badges, blog_parsed = [], [], [], [], [], None
        price = {"published": False, "prices": [], "contact_sales": False, "free_option": False}
        names, aud, thin = [], set(), []
        termset = set()
        for pg in f["pages"]:
            rec = {"kind": pg["kind"], "url": pg["url"], "status": pg["status"]}
            if pg["status"] == "ok":
                p = X.parse(pg["html"])
                rec["words"] = p["words"]
                if p["words"] < 80:
                    thin.append(pg["url"])
                h1 = next((t for lvl, t in p["headings"] if lvl == "h1"), p["title"]).split(" | ")[0].replace("|", "/")
                headlines.append({"page": pg["kind"], "url": pg["url"], "h1": h1, "title": p["title"], "meta": p["meta"]})
                for c in X.claims(p):
                    if c not in [x["text"] for x in all_claims]:
                        all_claims.append({"text": c, "page": pg["kind"], "url": pg["url"]})
                all_ctas += [c for c in X.ctas(p) if c not in all_ctas]
                all_badges += [b for b in X.badges(p) if b not in all_badges]
                aud |= set(X.audience(p))
                if pg["kind"] in ("home", "product"):
                    termset |= X.terms(p)
                if pg["kind"] == "pricing":
                    price = X.pricing(p)
                if pg["kind"] == "customers":
                    names = X.customers(p, name)
                if pg["kind"] == "blog":
                    blog_parsed = p
            pages.append(rec)
        comps[name] = {
            "base_url": site["base_url"], "pages": pages, "thin_pages": thin, "headlines": headlines, "claims": all_claims, "ctas": all_ctas,
            "badges": all_badges, "pricing": price, "customers": names, "audience": sorted(aud),
            "posts": X.posts(f["feed"], blog_parsed, as_of), "terms": sorted(termset),
        }
    return {"as_of": as_of.isoformat(), "competitors": comps}


def save(snap, outdir):
    d = Path(outdir) / "snapshots"
    d.mkdir(parents=True, exist_ok=True)
    text = json.dumps(snap, indent=1, ensure_ascii=False)
    (d / f"{snap['as_of']}.json").write_text(text, encoding="utf-8")
    (d / "latest.json").write_text(text, encoding="utf-8")


def load_snapshot(path):
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


def diff(prev, cur):
    """What changed for each competitor between two snapshots."""
    out = {}
    for name, c in cur["competitors"].items():
        p = (prev or {}).get("competitors", {}).get(name)
        if p is None:
            out[name] = ["First look: no earlier snapshot to compare."]
            continue
        ch = []
        ph = {h["page"]: h["h1"] for h in p["headlines"]}
        for h in c["headlines"]:
            if h["page"] in ph and ph[h["page"]] != h["h1"]:
                ch.append(f"Headline changed on the {h['page']} page: \"{ph[h['page']]}\" became \"{h['h1']}\".")
            elif h["page"] not in ph:
                ch.append(f"New page read: {h['page']} ({h['url']}).")
        for pg in p["pages"]:
            now = next((x for x in c["pages"] if x["kind"] == pg["kind"]), None)
            if pg["status"] == "ok" and now and now["status"] != "ok":
                ch.append(f"The {pg['kind']} page is no longer reachable ({now['status']}).")
        oc = {x["text"] for x in p["claims"]}; nc = {x["text"] for x in c["claims"]}
        ch += [f"New claim: \"{t}\"" for t in sorted(nc - oc)] + [f"Claim removed: \"{t}\"" for t in sorted(oc - nc)]
        ch += [f"New call to action: \"{t}\"" for t in sorted(set(c["ctas"]) - set(p["ctas"]))] + [f"Call to action gone: \"{t}\"" for t in sorted(set(p["ctas"]) - set(c["ctas"]))]
        ch += [f"New proof signal: {t}" for t in sorted(set(c["badges"]) - set(p["badges"]))] + [f"Proof signal removed: {t}" for t in sorted(set(p["badges"]) - set(c["badges"]))]
        ch += [f"New customer named: {t}" for t in sorted(set(c["customers"]) - set(p["customers"]))] + [f"Customer no longer shown: {t}" for t in sorted(set(p["customers"]) - set(c["customers"]))]
        pp, cp = p["pricing"], c["pricing"]
        if pp["published"] != cp["published"]:
            ch.append("Pricing is now published: " + ", ".join(cp["prices"]) if cp["published"] else "Pricing is no longer published.")
        elif cp["published"] and pp["prices"] != cp["prices"]:
            ch.append(f"Published prices changed: {', '.join(pp['prices'])} became {', '.join(cp['prices'])}.")
        if pp["free_option"] != cp["free_option"]:
            ch.append("A free trial or plan is now offered." if cp["free_option"] else "The free trial or plan is no longer offered.")
        if pp["contact_sales"] != cp["contact_sales"]:
            ch.append("'Contact sales' pricing appeared." if cp["contact_sales"] else "'Contact sales' pricing is gone.")
        po = {x["title"] for x in p["posts"]["latest"]}
        ch += [f"New post: \"{x['title']}\" ({x['date']})" for x in c["posts"]["latest"] if x["title"] not in po]
        ch += [f"Audience wording added: {t}" for t in sorted(set(c["audience"]) - set(p["audience"]))]
        out[name] = ch or ["No change found."]
    return out


def load_cues(data):
    f = Path(data) / "market" / "tag-cues.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def tag_claims(texts, cues):
    """Match claim text to the tags your own differentiators use, by phrase cues a person maintains in tag-cues.json."""
    hits = {}
    for t in texts:
        low = t.lower()
        for tag, phrases in cues.items():
            if any(p.lower() in low for p in phrases):
                hits.setdefault(tag, t)
    return hits


def category_map(cur, own_claims, own_tags):
    """How the category talks. Phrases are compared across competitors that were read."""
    comps = {n: set(c["terms"]) for n, c in cur["competitors"].items() if c["terms"]}
    n = len(comps)
    df = {}
    for name, ts in comps.items():
        for t in ts:
            df.setdefault(t, set()).add(name)
    need = max(2, math.ceil(n * 0.6))
    multi = lambda t: " " in t
    everyone = sorted([t for t, who in df.items() if len(who) >= need and multi(t)], key=lambda t: (-len(df[t]), t))[:12]
    only = {}
    for t, who in df.items():
        name = next(iter(who))
        if len(who) == 1 and multi(t) and not any(w in t for w in name.lower().split()):
            only.setdefault(name, []).append(t)
    only = {k: sorted(v)[:5] for k, v in only.items()}
    return {"n": n, "need": need, "everyone": everyone, "only": only}


def draft_rows(cur, cues, existing):
    """One draft row per competitor not already in competitors.csv, in the same columns, for a person to confirm."""
    have = {r["name"].lower() for r in existing}
    rows = []
    for name, c in cur["competitors"].items():
        if name.lower() in have:
            continue
        hits = tag_claims([x["text"] for x in c["claims"]] + [h["h1"] for h in c["headlines"]], cues)
        prod = next((x for x in c["claims"] if x["page"] == "product"), None) or (c["claims"][0] if c["claims"] else None)
        main = prod["text"] if prod else (c["headlines"][0]["h1"] if c["headlines"] else "[CONFIRM: nothing was read, the site may ask not to be read]")
        url = prod["url"] if prod else (c["headlines"][0]["url"] if c["headlines"] else c["base_url"])
        pr = c["pricing"]
        tier = "[CONFIRM] " + ("prices published: " + ", ".join(pr["prices"][:2]) if pr["published"] else "contact sales, no price shown" if pr["contact_sales"] else "no pricing page read")
        rows.append({"name": name, "claim": main, "claim_tags": ";".join(hits), "price_tier": tier, "source_url": url, "strengths": "",
                     "status": "DRAFT: confirm before copying to competitors.csv", "evidence": "; ".join(f"{t}: \"{s[:90]}\"" for t, s in list(hits.items())[:3])})
    return rows


def write_drafts(path, rows):
    cols = ["name", "claim", "claim_tags", "price_tier", "source_url", "strengths", "status", "evidence"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def write_social_template(path):
    if Path(path).exists():
        return
    with open(path, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerow(SOCIAL_COLS)


def load_social(data):
    f = Path(data) / "market" / "social-log.csv"
    return read_csv_rows(f) if f.exists() else []


def render(snap, changes, cmap, own, cues, drafts, social, existing):
    L = [f"# Competitor watch", "", f"Read on {snap['as_of']}. Public pages only. Everything below is a draft for a product marketer to confirm. It records what competitors say, never whether it is true or what they are good at.", ""]
    L += ["## What was read", "", "| Competitor | Pages read | Not read | Notes |", "|---|---|---|---|"]
    for name, c in snap["competitors"].items():
        ok = [p["kind"] for p in c["pages"] if p["status"] == "ok"]
        no = [f"{p['kind']} ({p['status']})" for p in c["pages"] if p["status"] != "ok"]
        notes = []
        if c["thin_pages"]:
            notes.append("thin pages, text may load with JavaScript and need a manual look")
        if any(p["status"] == "blocked" for p in c["pages"]):
            notes.append("the site's robots.txt asks not to be read, so nothing was fetched")
        L.append(f"| {name} | {', '.join(ok) or 'none'} | {', '.join(no) or '-'} | {'; '.join(notes) or '-'} |")
    L += ["", "## What changed since the last look", ""]
    for name, ch in changes.items():
        L += [f"**{name}**"] + [f"- {x}" for x in ch] + [""]
    L += ["## Each competitor now", ""]
    for name, c in snap["competitors"].items():
        if not c["headlines"]:
            L += [f"### {name}", "", "Nothing was read.", ""]
            continue
        pr = c["pricing"]
        has_pricing_page = any(p["kind"] == "pricing" and p["status"] == "ok" for p in c["pages"])
        price = ("published: " + ", ".join(pr["prices"][:3])) if pr["published"] else ("contact sales" if pr["contact_sales"] else ("pricing page read, no price shown" if has_pricing_page else "no pricing page found at the address listed"))
        L += [f"### {name}", "", f"- **Headline:** {c['headlines'][0]['h1']}",
              f"- **Who it says it is for:** {', '.join(c['audience']) or 'not stated in headlines'}",
              f"- **Claims on its pages:** " + (" | ".join(f"\"{x['text'][:110]}\" ({x['page']})" for x in c["claims"][:5]) or "none found"),
              f"- **Calls to action:** {', '.join(c['ctas']) or 'none found'}",
              f"- **Proof it shows:** badges and certifications: {', '.join(c['badges']) or 'none seen'}; customers named: {', '.join(c['customers']) or 'none seen'}",
              f"- **Pricing:** {price}{'; free trial or plan offered' if pr['free_option'] else ''}",
              "- **Content:** " + (f"{c['posts']['count_90d']} posts in the last 90 days (of {c['posts']['known']} dated posts found)" + f"; latest: \"{c['posts']['latest'][0]['title']}\"" if c["posts"]["known"] else "no dated posts found, so cadence is unknown. Add the blog's RSS feed to competitor-sites.csv, or check by hand"), ""]
    L += ["## How the category talks", ""]
    if cmap["n"] < 2:
        L += ["Too few competitors were read to compare.", ""]
    else:
        L += [f"Based on {cmap['n']} competitors read. A phrase counts as \"everyone\" when at least {cmap['need']} use it.", "",
              "**Phrases most competitors use (hard to stand out with these):** " + (", ".join(cmap["everyone"]) or "none"), ""]
        for k, v in cmap["only"].items():
            L.append(f"- Only {k}: {', '.join(v)}")
        L.append("")
    shared = {}
    for name, c in snap["competitors"].items():
        for tag in tag_claims([x["text"] for x in c["claims"]], cues):
            shared.setdefault(tag, []).append(name)
    L += ["## Your claims against what competitors say", "", "| Your differentiator | Tag | Competitors whose pages match it |", "|---|---|---|"]
    for d in own:
        L.append(f"| {d['claim']} | {', '.join(d['tags'])} | {', '.join(sorted({n for t in d['tags'] for n in shared.get(t, [])})) or 'none seen'} |")
    open_tags = [d["claim"] for d in own if not any(shared.get(t) for t in d["tags"])]
    L += ["", "**Your differentiators no competitor page matched (possible white space, confirm it is true and that buyers care):** " + (" | ".join(open_tags) or "none"), "",
          "Matching uses phrase cues in `market/tag-cues.json`. A person maintains them, so read the matches.", ""]
    L += ["## Draft rows for competitors.csv", ""]
    if drafts:
        L += [f"{len(drafts)} competitor(s) are not yet in `market/competitors.csv`. Drafts are in `competitors-draft.csv`. Confirm each claim, tag and price tier, add strengths from sales, then copy the row across.", ""]
        L += [f"- {r['name']}: {r['claim'][:100]} (tags: {r['claim_tags'] or 'none matched'})" for r in drafts] + [""]
    else:
        L += ["All competitors read are already in `market/competitors.csv`. Compare the changes above with those rows.", ""]
    L += ["## Social media and ads: look these up by hand", "",
          "Social platforms do not allow automated reading, so this part is a person's. Log what you find in `market/social-log.csv`, and it will appear here next run.", ""]
    for what, how in LOOKUPS:
        L.append(f"- **{what}:** {how}")
    L.append("")
    if social:
        L += ["### Observations logged by a person", "", "| Competitor | Date | Channel | Topic | Claim or offer |", "|---|---|---|---|---|"]
        L += [f"| {r['competitor']} | {r['date']} | {r['channel']} | {r['topic']} | {r['claim_or_offer']} |" for r in social]
        L.append("")
    L += ["## Limits", "",
          "- Pages that load their text with JavaScript can look empty here. The table above marks them for a manual look.",
          "- It reads what a site says. It does not know whether a claim is true, whether a price is current or what a competitor does well. Sales supplies that.",
          "- It only reads pages a site allows. If a site's robots.txt says no, nothing is fetched. Do not read pages behind a login or against a site's terms.",
          "- Claim and tag matching is by phrase and will miss and misfire. Read the evidence before you confirm a tag.", ""]
    return "\n".join(L)


def run(data, sites_csv, out, as_of, mode="folder", folder=None, delay=3.0, previous=None):
    data = Path(data); out = Path(out)
    sites = F.load_sites(sites_csv)
    root = folder or (data / "market" / "sites")
    fetched = [F.fetch_folder(s, root) if mode == "folder" else F.fetch_live(s, delay) for s in sites]
    snap = collect(fetched, as_of)
    prev = load_snapshot(previous or (out / "snapshots" / "latest.json"))
    changes = diff(prev, snap)
    cues = load_cues(data)
    existing = read_csv_rows(data / "market" / "competitors.csv") if (data / "market" / "competitors.csv").exists() else []
    from . import messaging
    prof = messaging.load_profile(data / "company" / "product-profile.json")
    ctx = messaging.analyze(data, as_of)
    own = prof["differentiators"]
    cmap = category_map(snap, [d["claim"] for d in own], [t for d in own for t in d["tags"]])
    drafts = draft_rows(snap, cues, existing)
    social = load_social(data)
    out.mkdir(parents=True, exist_ok=True)
    if ctx is not None:
        from . import moves
        (out / "positioning-moves.md").write_text(moves.build(ctx, snap, changes, cmap, cues, tag_claims), encoding="utf-8")
    (out / "competitor-watch.md").write_text(render(snap, changes, cmap, own, cues, drafts, social, existing), encoding="utf-8")
    write_drafts(out / "competitors-draft.csv", drafts)
    write_social_template(out / "social-log-template.csv")
    save(snap, out)
    return {"snapshot": snap, "changes": changes, "category": cmap, "drafts": drafts}
