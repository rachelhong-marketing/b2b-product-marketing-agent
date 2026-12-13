"""Positioning and go-to-market moves to consider, drawn from what competitors' public pages say and from your own proof.

These are options with their evidence, for a product marketer to accept, change or drop. Nothing here says a claim is true, and nothing is a decision.
A move that rests on a differentiator with no usable proof says so, and no claim is suggested without proof you can use."""
import re

from . import watch_extract as X

GENERIC_CTA = re.compile(r"demo|contact|talk to|request|get in touch|quote|sales|schedule|book", re.I)


def _shared(snap, cues, tag_claims):
    """tag -> competitors whose pages match it."""
    out = {}
    for name, c in snap["competitors"].items():
        for tag in tag_claims([x["text"] for x in c["claims"]] + [h["h1"] + " " + h["meta"] for h in c["headlines"]], cues):
            out.setdefault(tag, []).append(name)
    return out


def _list(xs):
    xs = list(xs)
    return ", ".join(xs[:-1]) + " and " + xs[-1] if len(xs) > 1 else (xs[0] if xs else "")


def build(ctx, snap, changes, cmap, cues, tag_claims):
    comps = {n: c for n, c in snap["competitors"].items() if c["headlines"]}
    shared = _shared(snap, cues, tag_claims)
    ranked = ctx["ranked"]
    proofs = ctx["proofs"]
    L = ["# Positioning and go-to-market moves to consider", "",
         f"Built {snap['as_of']} from {len(comps)} competitors' public pages and your proof register. These are options with their evidence. A product marketer accepts, changes or drops each one. "
         "Nothing here says a competitor claim is true. No claim is suggested unless you hold proof you can use today.", ""]
    if not comps:
        return "\n".join(L + ["No competitor pages were read, so there is nothing to base moves on. Check `competitor-sites.csv` and the 'What was read' table."])

    # 1. what the competitors lead with
    L += ["## 1. What competitors lead with", "", "| Competitor | Headline now | Who it names | Main proof shown | Price signal |", "|---|---|---|---|---|"]
    for n, c in comps.items():
        pr = c["pricing"]
        sig = "price shown" if pr["published"] else ("contact sales" if pr["contact_sales"] else "unknown")
        L.append(f"| {n} | {c['headlines'][0]['h1'][:90]} | {', '.join(c['audience']) or 'no one named'} | {', '.join(c['badges'][:3]) or 'none seen'} | {sig} |")
    L.append("")

    # 2. messaging moves
    L += ["## 2. Messaging changes to consider", ""]
    n = 0
    open_proven, open_unproven, crowded = [], [], []
    for x in ranked:
        d = x["d"]
        who = sorted({c for t in d["tags"] for c in shared.get(t, [])})
        if not who and x["usable"]:
            open_proven.append(x)
        elif not who:
            open_unproven.append(x)
        else:
            crowded.append((x, who))
    for x in open_proven:
        n += 1
        d = x["d"]
        L += [f"**{n}. Lead with \"{d['claim']}\".**", f"- Evidence: none of the competitor pages read make this claim, and you have usable proof: " + "; ".join(f"{proofs[p]['text']} [{p}]" for p in x["usable"]) + ".",
              "- Option: make it the first line of the homepage, the one-sheet headline and the opening of the sales pitch.",
              "- A person confirms: that buyers care (see the interview pains) and that the claim is still true today.", ""]
    for x in open_unproven:
        n += 1
        L += [f"**{n}. Get proof before you lead with \"{x['d']['claim']}\".**", "- Evidence: no competitor page makes this claim, so it is open ground, but you have no usable proof for it.",
              "- Option: ask product and customer success for a measurable result, get it approved and added to the proof register. Until then keep it out of headlines.", ""]
    for x, who in crowded:
        n += 1
        d = x["d"]
        verb = "makes" if len(who) == 1 else "make"
        L += [f"**{n}. Stop leading with \"{d['claim']}\" on its own.**", f"- Evidence: {_list(who)} also {'makes' if len(who) == 1 else 'make'} a matching claim.",
              "- Option: keep it as supporting copy, or pair it with proof that is specific to you" + (": " + "; ".join(f"{proofs[p]['text']} [{p}]" for p in x["usable"]) if x["usable"] else " (you have none usable yet, so get it first)") + ".",
              "- A person confirms: that the match is real. Matching is by phrase, so read the competitor page first.", ""]
    if cmap["everyone"] and cmap["n"] >= 2:
        n += 1
        own_text = " ".join(d["d"]["claim"] for d in ranked).lower()
        used = [p for p in cmap["everyone"] if p in own_text]
        words = '", "'.join(cmap["everyone"][:5])
        L += [f"**{n}. Watch the words everyone uses.**", f'- Evidence: most competitors use "{words}".' + (f" Your own claims use: {', '.join(used)}." if used else ""),
              "- Option: keep these words for search and navigation, and use more specific words in headlines.", ""]
    badges = sorted({b for c in comps.values() for b in c["badges"]})
    if badges:
        n += 1
        reg = " ".join(p["text"].lower() for p in proofs.values())
        miss = [b for b in badges if b.lower() not in reg]
        L += [f"**{n}. Check your own third-party proof.**", f"- Evidence: competitors show {', '.join(badges)}." + (f" None of these appear in your proof register: {', '.join(miss)}." if miss else ""),
              "- Option: if you hold equivalent reviews, awards or certifications, get them approved and added. If you do not, do not imply them.", ""]
    moved = {nm: [x for x in ch if x.startswith("Headline changed") or x.startswith("New claim")] for nm, ch in changes.items()}
    moved = {k: v for k, v in moved.items() if v}
    if moved:
        n += 1
        L += [f"**{n}. React to competitors that changed their message.**"]
        for nm, v in moved.items():
            L.append(f"- {nm}: {v[0]}")
        L += ["- Option: refresh each one's battlecard, and tell sales what changed this week.", ""]
    if n == 0:
        L += ["No messaging moves found. Add differentiators and proof to the product profile.", ""]

    # 3. angles
    L += ["## 3. Ways to position the product, to test", "", "Each is a starting point to test with buyers. They are not statements to publish.", ""]
    a = 0
    if open_proven:
        a += 1
        x = open_proven[0]
        L += [f"**Angle {a}: own the open ground.** Lead with \"{x['d']['claim']}\". It is the claim with usable proof that no competitor page makes.",
              f"- Against: {_list(comps)} each lead with something different (see table above), so you are not competing for the same sentence.", ""]
    big = max(comps.items(), key=lambda kv: len(kv[1]["claims"]) + len(kv[1]["badges"]) * 2) if comps else None
    if big and ranked:
        a += 1
        alt = open_proven[0] if open_proven else ranked[0]
        L += [f"**Angle {a}: a contrast with {big[0]}.** {big[0]} leads with \"{big[1]['headlines'][0]['h1'][:100]}\". The contrast to test is \"{alt['d']['claim']}\".",
              "- A person confirms: that buyers compare you with this competitor (check the lost-deal reasons), and that the contrast is fair to say in public.", ""]
    named = {w for c in comps.values() for w in c["audience"]}
    pers = [p for p in ctx["personas"] if p["interviews"] >= 2 or p["won"] >= 2]
    if pers:
        a += 1
        p = max(pers, key=lambda p: (p["won"], p["interviews"]))
        L += [f"**Angle {a}: speak to {p['name']} directly.** " + (f"Competitor headlines name {_list(sorted(named))} but none name {p['name'].lower()} or their titles ({', '.join(p['titles'])})." if named else f"No competitor headline names {p['name'].lower()}."),
              f"- Evidence from your own data: {p['won']} won deals and {p['interviews']} interviews with this buyer. Their pains: {', '.join(x for x, _ in p['pains'][:3]) or 'see the field guide'}.", ""]
    if a == 0:
        L += ["Not enough evidence for angles yet: add proof points and interviews.", ""]

    # 4. go to market
    L += ["## 4. Go-to-market changes to consider", ""]
    g = 0
    ctas = [t for c in comps.values() for t in c["ctas"]]
    if ctas:
        generic = [t for t in ctas if GENERIC_CTA.search(t)]
        if len(generic) >= max(2, int(len(ctas) * 0.6)):
            g += 1
            L += [f"**{g}. A different first step.** {len(generic)} of {len(ctas)} competitor calls to action are demo, contact or quote requests.",
                  "- Option: offer a lower-friction first step if the product can support it, such as a free assessment, a sample report from the buyer's own data, or a short self-serve check. A person decides whether sales and product can deliver it.", ""]
    pricing = [(nm, c["pricing"]) for nm, c in comps.items()]
    hidden = [nm for nm, p in pricing if not p["published"]]
    if len(hidden) >= max(1, len(pricing) - 1) and pricing:
        g += 1
        L += [f"**{g}. Pricing transparency.** {len(hidden)} of {len(pricing)} competitors show no price ({_list(hidden)}).",
              "- Option: publish a starting price or a range. Deal values in your own data can ground it. Finance and sales decide.", ""]
    free = [nm for nm, p in pricing if p["free_option"]]
    if free:
        g += 1
        fverb = "offers" if len(free) == 1 else "offer"
        L += [f"**{g}. A free option exists in the category.** {_list(free)} {fverb} a free trial or plan.", "- Option: decide whether a trial or pilot belongs in the plan, or how to answer \"why not free?\" in sales.", ""]
    topics = {t["theme"].lower() for t in ctx["profile"].get("topics", [])}
    titles = [p["title"] for c in comps.values() for p in c["posts"]["latest"]]
    uncovered = sorted({w for t in titles for w in X.terms({"title": t, "meta": "", "headings": []}) if " " in w and not any(w in tp or tp in w for tp in topics)})[:4]
    if titles:
        g += 1
        L += [f"**{g}. Content.** Recent competitor posts: " + "; ".join(f"\"{t}\"" for t in titles[:4]) + ".",
              f"- Option: compare these with your topic list ({', '.join(sorted(topics)) or 'none set'})." + (f" Phrases in their titles that match none of your topics: {', '.join(uncovered)}." if uncovered else ""), ""]
    active = sorted(((nm, c["posts"]["count_90d"]) for nm, c in comps.items() if c["posts"]["known"]), key=lambda x: -x[1])
    if active and active[0][1] >= 3:
        g += 1
        L += [f"**{g}. Cadence.** {active[0][0]} posted {active[0][1]} times in the last 90 days. Option: decide what your own cadence should be before you answer them.", ""]
    if g == 0:
        L += ["No go-to-market moves found from these pages.", ""]

    L += ["## What this does not tell you", "",
          "- Whether any competitor claim is true, or whether buyers believe it.",
          "- How well any of this performs. Test an angle with a few buyers or a small paid test before you rewrite the site.",
          "- What competitors do off their websites: events, sales calls and ads. Look those up by hand (see the competitor watch report).", ""]
    return "\n".join(L)
