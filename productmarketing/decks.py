"""Sales pitch deck outlines: one per buyer type, built only from approved messaging, usable proof and public competitor information.

The slide wording, the customer story and the closing ask are for a person to write. Each slide says what it is for and carries the evidence
that belongs on it. Speaker notes and the notes at the end are internal: delete them before the deck goes to a customer."""
NOTES = "## Notes for the presenter (internal, delete before sharing)"


def build(ctx, p):
    product, p_name = ctx["profile"]["product"], p["name"]
    lead = p["lead"][:3]
    proofs = []
    for _, x in lead:
        for pid in x["usable"]:
            if pid not in proofs:
                proofs.append(pid)
    pains = [a for a, _ in p["pains"][:3]]
    L = [f"# {product}: sales pitch deck outline for {p_name}", "",
         f"Draft outline. A person writes the slide text. Proof points shown are usable as of {ctx['as_of'].isoformat()}.", ""]

    def slide(n, title, purpose, body):
        L.extend([f"## Slide {n}: {title}", "", f"*Purpose:* {purpose}", ""] + body + [""])
    slide(1, "Title", "Name the buyer's problem, not the product.", ["- Headline: [MISSING: written by a person]", f"- Prepared for: {p_name} ({', '.join(p['titles'])})"])
    slide(2, "The problem, in their words", "Show you have heard them. Use what buyers said in interviews.",
          [f'- "{a}"' for a in pains] or ["- [MISSING] no interview pains recorded for this buyer yet."])
    slide(3, "What it costs them", "Put a number on the problem, using only approved proof.",
          [f"- {ctx['proofs'][pid]['text']} ({ctx['proofs'][pid]['source']}) [{pid}]" for pid in proofs[:2]] or ["- [MISSING] no usable proof point for the claims this buyer cares about."])
    slide(4, "A better way", "State the approach in one sentence, then the first message.", ["- Positioning sentence: [MISSING: written by a person]"] + [f"- {x['d']['claim']}" for _, x in lead[:1]])
    slide(5, "How it works", "Three claims, one slide each at most.", [f"- {x['d']['claim']}" for _, x in lead] or ["- [MISSING] no pillar answers this buyer's pains yet."])
    slide(6, "Proof", "Only proof you can use today.", [f"- {ctx['proofs'][pid]['text']} ({ctx['proofs'][pid]['source']}) [{pid}]" for pid in proofs] or ["- [MISSING] no usable proof."])
    comp_lines = []
    for c in ctx["competitors"]:
        ours = [x for x in ctx["ranked"] if c["name"] not in x["overlap"] and x["usable"]]
        if ours:
            comp_lines.append(f"- Against {c['name']} (say it only if asked): they lead with \"{c['claim']}\". We differ on: {ours[0]['d']['claim']}.")
    slide(7, "Why us, if they are comparing", "Keep it factual and public. Skip this slide unless the buyer is already comparing.", comp_lines or ["- [MISSING] no competitor tracked yet."])
    slide(8, "A customer like them", "A story from a similar company.", ["- Customer story: [MISSING: an approved customer story or quote]"])
    slide(9, "Next step", "One clear ask.", ["- Call to action: [MISSING: written by a person]"])
    L += ["---", "", NOTES, ""]
    L.append(f"- Lead buyer: {p_name}. Titles: {', '.join(p['titles'])}.")
    for a in p["objections"][:3] if p.get("objections") else []:
        L.append(f"- Likely objection: {a if isinstance(a, str) else a[0]}. Response: [MISSING: from sales]")
    if p["avoid"]:
        L.append("- Do not lead with: " + "; ".join(x["d"]["claim"] for x in p["avoid"]) + " (competitors make the same claim).")
    soon = [pid for pid in proofs if "expires soon" in ctx["proofs"][pid]["reason"]]
    if soon:
        L.append("- Proof expiring within 60 days: " + ", ".join(soon) + ". Refresh before this goes out.")
    L.append("")
    return "\n".join(L)
