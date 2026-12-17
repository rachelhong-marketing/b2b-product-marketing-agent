# B2B Product Marketing Agent

> **B2B Campaign Toolkit**, step 1 of 10
>
> **1. Position** → [2. Plan](https://github.com/rachelhong-marketing/b2b-campaign-assistant) → [3. Content](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) → [4. Audit](https://github.com/rachelhong-marketing/b2b-geo-audit-kit) → [5. Set up](https://github.com/rachelhong-marketing/b2b-paid-media-planner) → [6. Test](https://github.com/rachelhong-marketing/b2b-campaign-test-planner) → [7. Reach](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent) → [8. Report](https://github.com/rachelhong-marketing/b2b-campaign-reporting-agent) → [9. Prove](https://github.com/rachelhong-marketing/b2b-pipeline-attribution-tool) → [10. Optimize](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer)

A helper for the product marketer. It does the reading and drafting that comes before any campaign, so the product marketer can spend their time on the decisions.

**In plain terms, it answers four questions:**

1. **Who should we sell to?** It reads your past deals, sales notes and customer interviews, then suggests which kinds of customers are the best fit. This is the ideal customer profile (ICP).
2. **What should we say?** It drafts the main messages for each type of buyer, and shows what customers actually said that supports them.
3. **What can we prove?** It keeps a list of claims you can back up, who approved each one, and when it expires. If a claim has no approved proof, it won't be used.
4. **What are competitors saying?** It reads your competitors' public websites (slowly, and only where the site allows it), notes their headlines, claims, pricing signals and proof, and shows what changed since the last look. It then suggests positioning and messaging moves, such as which claim to lead with, which to stop leading with and where the open ground is. Social media and ad libraries are looked up by hand and logged.

**The product marketer decides.** The agent never picks the customer, never approves a claim, never writes the final positioning and never says a competitor's claim is true. Everything it drafts is marked DRAFT until a person confirms it.

The results go to the [Campaign Assistant](https://github.com/rachelhong-marketing/b2b-campaign-assistant) (step 2) and the [Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) (step 3). It works as a Claude Code skill (you ask for it) or an agent (it runs on its own). A small Python tool does the counting and checking.

All data here is made up. Fernhill Software is a fictional company. It sells the Fernhill Data Quality Platform, which finds and merges duplicate customer records across systems. The same company, product, buyers and competitors appear across the toolkit.

## What you give it, and what you get back

### What you give it

Export these from your own systems as CSV files (names removed) and put them in one data folder. [docs/data-guide.md](docs/data-guide.md) shows the columns and how to export each one. The first four are the minimum.

| You provide | What it is | Where it usually comes from |
|---|---|---|
| Closed deals | Won and lost deals: segment, size, deal value, days to close, reason lost, still a customer after 12 months | Your CRM |
| Target account list | The accounts sales and marketing are going after | Your CRM or ABM tool |
| Sales notes | Short notes from sales about why deals were won or lost | Sales team |
| Customer interviews | Notes from customer and prospect calls: who they are, their pain, what they asked | Interview notes, call recordings |
| Competitor claims | What competitors say publicly about themselves. `watch` reads their public pages, suggests positioning moves and drafts rows for you to confirm | Their websites, or the `watch` command |
| Proof points | Each claim you want to make, its source, who approved it, and when it expires | Product marketer |
| Product profile | Your differentiators, buyer types, topics and words to avoid | Product marketer |
| Approved copy and word list (optional) | Published copy you're happy with, and words to use and avoid | Brand and content team |

### What you get back

| Output | What it looks like | Example |
|---|---|---|
| Customer fit ranking | Which customer types win, keep and pay best, and which the target list is missing | [Positioning and messaging](docs/example-positioning-and-messaging.md) |
| Positioning and messaging draft | Positioning statement parts and messaging pillars, each with its evidence | [Positioning and messaging](docs/example-positioning-and-messaging.md) |
| Proof point list | Which claims you can use today, which are about to expire and which can't be used | [Positioning and messaging](docs/example-positioning-and-messaging.md) |
| Persona field guides | For each buyer type: their pains, triggers, objections and what to lead with | [Field guide](docs/examples/field-guide-analytics-leader.md) |
| Battlecards | One page per competitor, for sales, from public information | [Battlecard](docs/examples/battlecard-clearline-data.md) |
| Competitor watch | What competitors' public pages say now, what changed since the last look, how the category talks, and draft rows for the competitor list | [Competitor watch](docs/examples/competitor-watch.md) |
| One-sheets | A customer-facing page using only approved, in-date proof | [One-sheet](docs/examples/one-sheet-data-leader.md) |
| Sales pitch deck outline | Nine slides per buyer type: their problem in their words, what it costs, the approach, proof, a comparison slide, a customer story slot and the next step. The words are left for a person | [Pitch deck](docs/examples/pitch-deck-data-leader.md) |
| Positioning and go-to-market moves | From competitors' public pages and your proof: which claim to lead with, which to stop leading with, angles to test, and go-to-market changes to consider. Each is an option with its evidence | [Positioning moves](docs/examples/positioning-moves.md) |
| Sales playbook outline | The confirmed customer, buyers, messages and objections, ready for sales to fill in | [Playbook](docs/examples/playbook-outline.md) |
| Interview guide and survey | Questions that fill the gaps in your evidence | [Interview guide](docs/examples/interview-guide.md) and [survey](docs/examples/survey.md) |
| Brand voice guide | Patterns found in your approved copy, and a check for new drafts | [Voice guide](docs/examples/voice-guide.md) |
| Files for steps 2 and 3 | `positioning.json` and `brand-profile.json`, which the next tools read | [Hand-off](#hand-off-to-the-next-steps) |

Everything is a draft. The product marketer decides the customer, approves each claim and writes the final words.

## Why this exists

Campaigns fail upstream. If the team has not agreed on who the buyer is and what is true about the product, the theme, the content and the ads all inherit the guesswork. This tool puts the evidence on the table first: which segments you actually win and keep, what the target list and the sales team say, what buyers say hurts, what competitors already claim, and which of your claims you can prove today.

It does not replace the product marketer. The ideal customer profile, the final positioning and the approval of every claim stay with a person. The agent does the reading, counting, drafting and checking that takes the most time.

## What the agent does and what the product marketer decides

| Job | The agent | The product marketer |
|---|---|---|
| Ideal customer profile (ICP) | Ranks segments from closed deals, finds patterns in the target account list, compares the list with wins, counts sales notes, and says how many deals each pattern rests on | Decides which segments are the ICP and records it. Until then the profile is marked DRAFT everywhere |
| Persona field guides | Fills in each persona's pains, triggers and objections from interviews and deals, and what to lead with | Writes the message for each persona |
| Positioning and messaging | Drafts the statement parts and picks pillars from claims that have usable proof and that no tracked competitor makes | Writes the sentences and signs off |
| Proof points | Keeps a register with source, approver and expiry date, and flags anything unusable | Approves each proof point |
| Competitors | Flags claims competitors also make so you do not lead with them | Chooses what to claim |
| Objections | Lists them from lost deals | Supplies the responses with sales |

## What it produces

| Output | Command | Built from | A person adds |
|---|---|---|---|
| Positioning and messaging document, with ICP hypotheses | `build` | Deals, target accounts, sales notes, interviews, competitors, proof register | The ICP decision, the positioning sentences, approvals |
| Persona field guides | `fieldguides` | Interviews, deals, pillars, usable proof | The message for each persona, first-call questions |
| One-sheet drafts (external) | `onesheets` | Approved pillars and usable proof only | Headline, problem, customer quote, call to action |
| Sales pitch deck outlines | `decks` | Interview pains, usable proof, pillars, public competitor claims | Slide wording, customer story, call to action, objection responses |
| Competitor watch and positioning moves (internal) | `watch` | Competitors' public pages (saved copies, or `--live`), your last snapshot, your own claims and proof, `market/tag-cues.json`, a hand-kept social log | Accept or drop each suggested move; confirm each draft row, the tags and the price tier; look up social posts and ads by hand |
| Battlecards (internal) | `battlecards` | Public competitor claims, your deals and sales notes | Strengths, how to handle them, from sales |
| Sales playbook outline | `playbook` | The confirmed ICP, personas, pillars, objections | The talk tracks, handoff rules |
| Interview guide and survey question set | `research` | The gaps in the evidence: thin personas, claims without proof, undecided segments, objections, competitors with no strengths | Who to talk to, edits to the questions, the answers |
| Brand voice guide (draft) | `voice` | Your approved copy, voice note, avoid list and terminology | Which patterns are the voice, before-and-after examples |
| Asset check | `check-asset` | The proof register and your avoid list | Fixes |
| Voice check | `voice-check` | The voice guide inputs | Fixes |

In terms of what a product marketing team does: it supports **positioning** (personas, differentiation, field guides, one-sheets), **market intelligence** (win and loss counts, gaps, battlecards, competitor watch) and **go-to-market** (competitor watch, positioning moves), and it drafts the skeleton for **enablement** (one-sheets, sales pitch deck outlines and the playbook outline). The research plan supports the feedback loop. It does not design slides, make training courses, demos or email nurtures, and it does not send surveys or run interviews. Examples of each output are in `docs/examples/`.

## What it does

```
Closed deals + target accounts + sales notes + interviews + competitors + proof register
        |
   rank segments --> compare with target list --> persona guides --> pillars --> flag gaps
        |
Positioning and messaging document  +  positioning.json  +  starter brand profile
        |
Product marketer records decisions (decide)  -->  ICP status becomes CONFIRMED
```

## Quick start

```bash
python3 -m productmarketing build --data sample-data --out-dir output --as-of 2026-11-24
python3 -m productmarketing check output/positioning-and-messaging.md --profile sample-data/company/product-profile.json
python3 -m productmarketing icp --data sample-data
python3 -m productmarketing proofs --data sample-data --as-of 2026-11-24
python3 -m productmarketing watch --data sample-data --out-dir output/watch --as-of 2026-11-24
python3 -m productmarketing decks --data sample-data --out-dir output --as-of 2026-11-24
python3 -m productmarketing battlecards --data sample-data --out-dir output --as-of 2026-11-24
python3 -m productmarketing fieldguides --data sample-data --out-dir output --as-of 2026-11-24
python3 -m productmarketing onesheets --data sample-data --out-dir output --as-of 2026-11-24
python3 -m productmarketing playbook --data sample-data --out-dir output --as-of 2026-11-24
python3 -m productmarketing research --data sample-data --out-dir output --as-of 2026-11-24
python3 -m productmarketing voice --data sample-data --out-dir output --as-of 2026-11-24
python3 -m productmarketing voice-check my-draft.md --data sample-data
python3 -m productmarketing check-asset output/one-sheets/data-leader.md --data sample-data --as-of 2026-11-24
python3 -m productmarketing decide --data my-data --segment "Retail, 1000-10000" --decision confirmed --by "Your Name"
python3 -m unittest discover -s tests
```

`check` fails on a fresh build on purpose. It passes only when the ICP has a recorded decision, every [MISSING] slot is filled, every pillar has at least 2 usable proof points, no word from your avoid list appears, and every acronym is spelled out. `decide` records a decision only when it is given a decision and a name.

## Inputs

See [docs/data-guide.md](docs/data-guide.md) for columns and how to export each one.

| File | What it is |
|---|---|
| `customers/deals.csv` | Closed deals from your CRM, names removed |
| `accounts/target-accounts.csv` | The target account list (ids and attributes, no names) |
| `customers/sales-input.csv` | Short notes from sales, tied to a deal |
| `customers/interviews.csv` | Customer interview and call notes |
| `market/competitors.csv` | Public competitor claims you have confirmed |
| `market/competitor-sites.csv` | Competitors to watch: name, base URL, pages to read (`kind:path`), optional RSS feed |
| `market/tag-cues.json` | Phrases that map a competitor's wording to your differentiator tags. A person keeps it |
| `market/social-log.csv` | Optional. Posts and ads a person found by hand: competitor, date, channel, topic, claim or offer, link |
| `company/product-profile.json` | Differentiators, personas, content topics, words to avoid |
| `company/proof-points.csv` | The proof-point register |
| `company/approved-copy/` | Copy that is already approved and published (for the voice guide) |
| `company/terminology.csv` | Words to use and not use (for the voice guide and check) |
| `decisions/icp-decisions.csv` | The product marketer's ICP decisions (written by `decide`) |

## Example output

All data here is made up (the same fictional company as the [Campaign Assistant](https://github.com/rachelhong-marketing/b2b-campaign-assistant)). The full file is [docs/example-positioning-and-messaging.md](docs/example-positioning-and-messaging.md).

### The short version

Here is what the agent tells the product marketer from the sample data:

- **Best fit so far:** retail and financial services companies with 1,000 to 10,000 employees. Retail wins 64% of its deals and keeps 78% of its customers a year later. Financial services wins 58% and has the biggest deals, about $95,000.
- **Not sure yet:** healthcare. It wins 38% of its deals, but sales has barely targeted it, so there isn't enough to say. The agent marks it "needs decision" for the product marketer.
- **Your target list doesn't match your wins.** Insurance is on the list (6 accounts) but you've never won a deal there. Healthcare has 3 wins but only 1 account on the list. Ask why before spending money on either.
- **Three claims are ready to use, and two are about to expire.** "Setup in under two weeks" and "Customers cut data cleanup time by 40%" are approved but expire on 2026-12-31. One claim expired in September, and one was never approved, so neither can be used in a campaign.

The product marketer reads this, agrees or disagrees, and records the decision. The tables below are the evidence behind it.

### Evidence 1: which customers win

How to read it: each row is a type of customer. A higher score means a better fit, based on how often you win, deal size, how fast deals close and how many customers stay.

| Customer type | Deals closed | Won | Average deal | Days to close | Still a customer after 12 months | Fit score | Accounts on target list | Decision |
|---|---|---|---|---|---|---|---|---|
| Financial services, 1,000 to 10,000 employees | 12 | 58% | $94,643 | 120 | 71% | 59.7 | 19 | confirmed |
| Retail, 1,000 to 10,000 employees | 14 | 64% | $69,463 | 87 | 78% | 58.6 | 22 | confirmed |
| Healthcare, 1,000 to 10,000 employees | 8 | 38% | $68,850 | 98 | 67% | 40.0 | 1 | needs decision |

### Evidence 2: do the target list and the wins match?

- On the list, no wins: Insurance, 1,000 to 10,000 employees (6 accounts, 0 closed deals). Ask why before spending on it.
- Winning where the list barely looks: Healthcare, 1,000 to 10,000 employees (3 wins, 1 account on the list).

### Evidence 3: which claims you can use

How to read it: "usable" means the claim has a source, someone approved it, and it hasn't expired. Anything else stays out of campaigns.

| Claim | Where it comes from | Can you use it? |
|---|---|---|
| Teams spend 30% of their week fixing data | 2025 customer survey of 120 people | Yes, until 2026-12-31 (expires soon) |
| Customers cut data cleanup time by 40% | 2025 customer survey of 120 people | Yes, until 2026-12-31 (expires soon) |
| Setup in under two weeks | 2025 implementation records | Yes, until 2026-12-31 (expires soon) |
| Made-up: a regional bank merged its customer records and month-end reports did not change | customer webinar | Yes, until 2027-06-30 |
| Made-up: duplicate count shown within one day of connecting a system | implementation note | Yes, until 2027-05-01 |
| Made-up: the first scan found duplicates in all 20 pilot accounts | pilot summary | No, expired 2026-09-30 |
| Made-up: a retailer cut duplicate customer records by half in one quarter | customer story | No, never approved |

The full document also shows who approved each claim and which message it supports.

## Hand-off to the next steps

| File | Goes to | What it carries |
|---|---|---|
| `positioning.json` | [Campaign Assistant](https://github.com/rachelhong-marketing/b2b-campaign-assistant) (step 2) | ICP status and confirmed segments, personas with what to lead with, pillars with usable proof, the proof register status, competitors, words to avoid |
| `brand-profile.json` | [Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) (step 3) | Audiences, themes with trigger phrases and fit, competitors, words to avoid. The campaign block is added after step 2 |

If the ICP is still a DRAFT, the exported files say so. A test loads the exported profile into the Content Strategy Assistant to make sure the two fit.

## Three ways to use it

| Way | What you do | Files |
|---|---|---|
| Skill (on demand) | Ask Claude Code to build positioning from a data folder, then work through the decisions with you | `.claude/skills/product-marketing/SKILL.md` |
| Agent (refresh each quarter or after a big change) | Copy `.claude/agents/product-marketing-agent.md` into your project | `.claude/agents/`, `prompts/refresh.md`, `docs/agent-spec.md` |

## Guardrails and limits

- **The product marketer decides.** The agent never records an ICP decision, never approves a proof point and never signs off a claim. `decide` refuses an empty name.
- **Evidence first.** Every pillar shows its proof and source. Gaps are [MISSING]. Objection responses and the positioning sentences are left for people. They are never invented.
- **No usable proof, no pillar.** Proof must have a source, an approver and an approval date, and be in date.
- **One-sheets are for customers, so they are stricter.** The body carries no interview counts or internal research, only proof points that are usable today. `check-asset` fails a one-sheet that breaks this.
- **Battlecards are internal and use public information about competitors only.** What a competitor is good at and how to handle them are left [MISSING] for sales to supply.
- **The research plan invents no findings.** It says where evidence is thin and drafts neutral questions. Consent, quoting rules and any offer to participants are for the product marketer and company policy.
- **The voice guide describes patterns in approved copy.** A thin sample is labeled. The product marketer decides which patterns are the voice, and the before-and-after examples are left for a person to write.
- **A target list is not proof of fit.** It reflects how the list was built. The document compares it with wins before anyone relies on it.
- **Small groups are not ranked.** A segment needs 5 closed deals and 3 wins. Sales notes are counted by segment and show how many reps said it.
- **Scores compare options in one run.** They are not forecasts, and a few deals move them a lot.
- **Competitor watch reads public pages only, slowly, and obeys robots.txt.** A site that asks not to be read is skipped. There is no social media scraping: LinkedIn and the ad libraries are looked up by a person and logged in `social-log.csv`. It records what a site says, not whether it is true. Rows it drafts for `competitors.csv` are marked DRAFT with strengths left empty. Pages that load text with JavaScript may come back thin.
- **Competitor data is public information only.** Do not use confidential or leaked material.
- **Customer privacy.** Keep names out of the files. Keep your own data in a private folder, not in this repo.

## Repo layout

```
.claude/skills/product-marketing/SKILL.md   the skill
.claude/agents/product-marketing-agent.md   the agent
prompts/refresh.md                          refresh prompt
productmarketing/                           icp, accounts, sales, decisions, proofs, personas, messaging, battlecards,
                                            fieldguides, onesheets, decks, playbook, research, voice, watch, moves, export, check, cli
sample-data/                                made-up deals, accounts, notes, interviews, competitors, proof points, approved copy, decisions
docs/                                       data guide, example outputs (docs/examples), agent spec
tests/                                      83 tests
```

## The B2B Campaign Toolkit

Ten tools, one per step of a B2B campaign, from positioning to optimizing live spend. Each works on its own; together they cover the whole cycle. All sample data is made up.

| Step | Tool | What it does |
|---|---|---|
| 1. Position | **B2B Product Marketing Agent** (this repo) | Assist the product marketer: draft ideal customer profile hypotheses from deals, target accounts and sales notes, read competitors' public websites for competitive intelligence, and suggest positioning and messaging moves, plus persona guides, pitch deck outlines and messaging pillars backed by approved proof. The product marketer decides. |
| 2. Plan | [B2B Campaign Assistant](https://github.com/rachelhong-marketing/b2b-campaign-assistant) | Turn the positioning into a campaign angle, write the campaign plan and core brief, then draft execution briefs, keywords, landing page and ad copy, all checked before launch. |
| 3. Content | [B2B Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant) | Pick content topics inside the campaign angle from audience questions, news, competitors and keyword data, outline and check each piece so search and AI answer tools can quote it, and log whether AI answers cite you. |
| 4. Audit | [B2B GEO Audit Kit](https://github.com/rachelhong-marketing/b2b-geo-audit-kit) | Check that your pages can be found and quoted by search and AI answer tools, and audit the content strategy for coverage gaps, stale and competing pages and funnel balance. |
| 5. Set up | [B2B Paid Media Planner](https://github.com/rachelhong-marketing/b2b-paid-media-planner) | Forecast budget by channel from past results, plan channels and retargeting, then build and check tracking links before launch. |
| 6. Test | [B2B Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner) | Plan tests in waves, let the ad platform call the winner, check MQLs, and size tests when volume is small. |
| 7. Reach | [B2B Account Outreach and Nurture Agent](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent) | After launch, route leads to nurture or the SDR, find the gaps in target-account contacts from ZoomInfo or Clay, match LinkedIn followers and post engagers to your target accounts, and draft sequences, nurture emails and soft first notes for a person to approve. |
| 8. Report | [B2B Campaign Reporting Agent](https://github.com/rachelhong-marketing/b2b-campaign-reporting-agent) | Consolidate ad platform and CRM data into one file, check every channel and funnel stage for gaps, and draft insights. |
| 9. Prove | [B2B Pipeline Attribution Tool](https://github.com/rachelhong-marketing/b2b-pipeline-attribution-tool) | Check the CRM data can be trusted, then show sourced and influenced pipeline. |
| 10. Optimize | [B2B Paid Media Optimizer](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer) | Read ad results, find waste, wearing-out creatives and awareness problems, and recommend a capped budget move and the next tests. |

### Which tool is for your role

Teams are organized by function, and the steps cut across them. Start here:

| If you are a... | Start with |
|---|---|
| Product marketer | [1. Product Marketing Agent](https://github.com/rachelhong-marketing/b2b-product-marketing-agent) |
| Demand gen or campaign manager | [2. Campaign Assistant](https://github.com/rachelhong-marketing/b2b-campaign-assistant), [5. Paid Media Planner](https://github.com/rachelhong-marketing/b2b-paid-media-planner), [6. Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner), [7. Account Outreach and Nurture Agent](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent), [10. Paid Media Optimizer](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer) |
| Content marketer or SEO owner | [3. Content Strategy Assistant](https://github.com/rachelhong-marketing/b2b-content-strategy-assistant), [4. GEO Audit Kit](https://github.com/rachelhong-marketing/b2b-geo-audit-kit) |
| Paid media manager | [5. Paid Media Planner](https://github.com/rachelhong-marketing/b2b-paid-media-planner), [6. Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner), [10. Paid Media Optimizer](https://github.com/rachelhong-marketing/b2b-paid-media-optimizer) |
| SDR or ABM team | [7. Account Outreach and Nurture Agent](https://github.com/rachelhong-marketing/b2b-outreach-nurture-agent) |
| Marketing operations or analytics | [6. Campaign Test Planner](https://github.com/rachelhong-marketing/b2b-campaign-test-planner), [8. Campaign Reporting Agent](https://github.com/rachelhong-marketing/b2b-campaign-reporting-agent), [9. Pipeline Attribution Tool](https://github.com/rachelhong-marketing/b2b-pipeline-attribution-tool) |

## About the author

**Rachel Hong** has worked in B2B demand generation and marketing analytics for more than ten years, at marketing and advertising technology companies. She builds campaigns, reporting and the AI workflows that help marketing teams plan and measure them.

[LinkedIn](https://www.linkedin.com/in/rachelhongatbaruch/)

## License

MIT. See `LICENSE`.
