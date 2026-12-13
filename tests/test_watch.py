import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from productmarketing import cli, watch, watch_extract as X, watch_fetch as F

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "sample-data"
SITES = F.load_sites(DATA / "market" / "competitor-sites.csv")
NOW = date(2026, 11, 24)
THEN = date(2026, 10, 24)


def snap(folder, when):
    return watch.collect([F.fetch_folder(s, DATA / "market" / folder) for s in SITES], when)


class Fetch(unittest.TestCase):
    def test_robots_txt_that_disallows_everything_stops_the_read(self):
        f = F.fetch_folder(next(s for s in SITES if s["name"] == "Mergewise"), DATA / "market" / "sites")
        self.assertTrue(all(p["status"] == "blocked" and p["html"] == "" for p in f["pages"]))

    def test_open_sites_are_read(self):
        f = F.fetch_folder(SITES[0], DATA / "market" / "sites")
        self.assertEqual([p["status"] for p in f["pages"]], ["ok"] * 5)

    def test_missing_page_is_reported_not_invented(self):
        f = F.fetch_folder(SITES[0], DATA / "market" / "sites-previous")
        self.assertEqual(next(p for p in f["pages"] if p["kind"] == "pricing")["status"], "missing")

    def test_live_mode_obeys_robots_and_marks_404(self):
        site = {"name": "Live Co", "base_url": "https://live.example/", "pages": [("home", "/"), ("pricing", "/pricing"), ("product", "/private/x")], "feed": "", "notes": ""}
        calls = []

        def fake(url, timeout=15):
            calls.append(url)
            if url.endswith("robots.txt"):
                return 200, "User-agent: *\nDisallow: /private/\n"
            if url.endswith("pricing"):
                return 404, None
            return 200, "<html><title>x</title><h1>Hello</h1></html>"
        with mock.patch.object(F, "_get", fake), mock.patch.object(F.time, "sleep"):
            r = F.fetch_live(site, delay=0)
        st = {p["kind"]: p["status"] for p in r["pages"]}
        self.assertEqual(st, {"home": "ok", "pricing": "missing", "product": "blocked"})
        self.assertNotIn("https://live.example/private/x", calls)

    def test_live_mode_waits_between_requests(self):
        site = {"name": "Live Co", "base_url": "https://live.example/", "pages": [("home", "/"), ("product", "/p")], "feed": "", "notes": ""}
        with mock.patch.object(F, "_get", lambda url, timeout=15: (200, "<h1>a</h1>")), mock.patch.object(F.time, "sleep") as sl:
            F.fetch_live(site, delay=3)
        self.assertEqual(sl.call_count, 2)


class Extract(unittest.TestCase):
    def page(self, name, slug="clearline-data"):
        return X.parse((DATA / "market" / "sites" / slug / name).read_text(encoding="utf-8"))

    def test_claims_have_numbers_or_superlatives(self):
        c = X.claims(self.page("index.html"))
        self.assertIn("Up and running in 5 days.", c)
        self.assertFalse(any("Made-up page" in x for x in c))

    def test_calls_to_action(self):
        self.assertEqual(X.ctas(self.page("index.html")), ["Get a quote", "Book a demo"])

    def test_badges_are_whole_words(self):
        self.assertIn("G2", X.badges(self.page("index.html")))
        self.assertIn("SOC 2", X.badges(self.page("index.html", "datavault-pro")))

    def test_pricing_published_contact_sales_and_free(self):
        self.assertEqual(X.pricing(self.page("pricing.html"))["prices"], ["$15,000", "$2,000 per month"])
        self.assertTrue(X.pricing(self.page("pricing.html", "datavault-pro"))["contact_sales"])
        self.assertFalse(X.pricing(self.page("pricing.html", "datavault-pro"))["published"])
        self.assertTrue(X.pricing(self.page("pricing.html", "purestream"))["free_option"])

    def test_audience_and_customers(self):
        self.assertIn("revenue teams", X.audience(self.page("index.html", "purestream")))
        self.assertEqual(X.customers(self.page("customers.html", "datavault-pro")), ["Atlas Capital", "Meridian Insurance"])

    def test_thin_page_is_detected(self):
        self.assertLess(X.parse("<h1>Hi</h1><p>Short.</p>")["words"], 80)

    def test_posts_from_feed_and_cadence(self):
        feed = (DATA / "market" / "sites" / "purestream" / "feed.xml").read_text(encoding="utf-8")
        p = X.posts(feed, None, NOW)
        self.assertEqual(p["count_90d"], 4)
        self.assertEqual(p["latest"][0]["title"], "Real-time sync explained")


class Diff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.new = snap("sites-previous", THEN), snap("sites", NOW)
        cls.ch = watch.diff(cls.old, cls.new)

    def test_headline_change_is_reported(self):
        self.assertTrue(any("Headline changed" in x and "finance teams" in x for x in self.ch["Clearline Data"]))

    def test_new_pricing_page_and_badge_and_customer(self):
        t = " ".join(self.ch["Clearline Data"])
        self.assertIn("Pricing is now published", t)
        self.assertIn("New proof signal: G2", t)
        self.assertIn("New customer named: Maple Insurance", t)

    def test_changed_claim_and_new_posts(self):
        t = " ".join(self.ch["Clearline Data"])
        self.assertIn('Claim removed: "Up and running in 10 days."', t)
        self.assertIn("New post:", t)

    def test_free_plan_appearing(self):
        self.assertIn("A free trial or plan is now offered.", self.ch["Purestream"])

    def test_no_change_is_said_plainly(self):
        self.assertEqual(self.ch["Datavault Pro"], ["No change found."])

    def test_first_look_has_nothing_to_compare(self):
        self.assertEqual(watch.diff(None, self.new)["Purestream"], ["First look: no earlier snapshot to compare."])


class Drafts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = snap("sites", NOW)
        cls.cues = watch.load_cues(DATA)

    def test_competitors_already_tracked_are_not_redrafted(self):
        existing = [{"name": "Clearline Data"}, {"name": "Datavault Pro"}, {"name": "Purestream"}]
        self.assertEqual([r["name"] for r in watch.draft_rows(self.s, self.cues, existing)], ["Mergewise"])

    def test_drafts_leave_strengths_empty_and_are_marked(self):
        rows = watch.draft_rows(self.s, self.cues, [])
        self.assertTrue(rows and all(r["strengths"] == "" and r["status"].startswith("DRAFT") for r in rows))
        self.assertTrue(all(r["price_tier"].startswith("[CONFIRM]") for r in rows))

    def test_unread_competitor_is_marked_not_guessed(self):
        r = next(x for x in watch.draft_rows(self.s, self.cues, []) if x["name"] == "Mergewise")
        self.assertIn("[CONFIRM", r["claim"])
        self.assertEqual(r["claim_tags"], "")

    def test_tags_come_from_cues(self):
        r = next(x for x in watch.draft_rows(self.s, self.cues, []) if x["name"] == "Datavault Pro")
        self.assertIn("audit trail", r["claim_tags"])
        self.assertIn("governance", r["claim_tags"])

    def test_category_map(self):
        m = watch.category_map(self.s, [], [])
        self.assertEqual(m["n"], 3)
        self.assertIn("customer data", m["everyone"])


class Run(unittest.TestCase):
    def test_end_to_end_and_repeatable(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for out in (a, b):
                watch.run(DATA, DATA / "market" / "competitor-sites.csv", out, NOW)
            for f in ("competitor-watch.md", "competitors-draft.csv", "social-log-template.csv", "snapshots/latest.json", "snapshots/2026-11-24.json"):
                self.assertTrue((Path(a) / f).exists(), f)
            self.assertEqual((Path(a) / "competitor-watch.md").read_text(encoding="utf-8"), (Path(b) / "competitor-watch.md").read_text(encoding="utf-8"))

    def test_second_run_compares_with_the_first(self):
        with tempfile.TemporaryDirectory() as out:
            r1 = watch.run(DATA, DATA / "market" / "competitor-sites.csv", out, THEN, folder=DATA / "market" / "sites-previous")
            self.assertIn("First look", r1["changes"]["Purestream"][0])
            r2 = watch.run(DATA, DATA / "market" / "competitor-sites.csv", out, NOW)
            self.assertIn("A free trial or plan is now offered.", r2["changes"]["Purestream"])

    def test_report_says_it_does_not_judge_and_lists_manual_lookups(self):
        with tempfile.TemporaryDirectory() as out:
            watch.run(DATA, DATA / "market" / "competitor-sites.csv", out, NOW)
            t = (Path(out) / "competitor-watch.md").read_text(encoding="utf-8")
            for s in ("never whether it is true", "LinkedIn Ad Library", "Google Ads Transparency Center", "Meta Ad Library", "robots.txt"):
                self.assertIn(s, t)

    def test_social_log_is_included_when_a_person_adds_it(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "data"
            shutil.copytree(DATA, d)
            with open(d / "market" / "social-log.csv", "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(watch.SOCIAL_COLS)
                w.writerow(["Purestream", "2026-11-20", "LinkedIn post", "Free plan launch", "Free plan for 1,000 records", ""])
            watch.run(d, d / "market" / "competitor-sites.csv", Path(tmp) / "out", NOW)
            self.assertIn("Free plan launch", (Path(tmp) / "out" / "competitor-watch.md").read_text(encoding="utf-8"))

    def test_cli_watch_command(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertEqual(cli.main(["watch", "--data", str(DATA), "--out-dir", out, "--as-of", "2026-11-24"]), 0)
            self.assertTrue((Path(out) / "competitor-watch.md").exists())

    def test_build_still_uses_only_confirmed_competitors(self):
        self.assertNotIn("Mergewise", (DATA / "market" / "competitors.csv").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()


class Moves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tempfile as tf
        cls.tmp = tf.TemporaryDirectory()
        watch.run(DATA, DATA / "market" / "competitor-sites.csv", cls.tmp.name, THEN, folder=DATA / "market" / "sites-previous")
        watch.run(DATA, DATA / "market" / "competitor-sites.csv", cls.tmp.name, NOW)
        cls.t = (Path(cls.tmp.name) / "positioning-moves.md").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_open_ground_with_proof_is_suggested_with_the_proof(self):
        self.assertIn('Lead with "Merge them', self.t)
        self.assertIn("[p2]", self.t)

    def test_a_claim_a_competitor_also_makes_is_not_a_lead(self):
        self.assertIn('Stop leading with "Set up in under two weeks" on its own', self.t)
        self.assertIn("Clearline Data also makes", self.t)

    def test_no_claim_is_suggested_without_usable_proof(self):
        import re
        for m in re.finditer(r'\*\*\d+\. Lead with "(.*?)"', self.t):
            body = self.t.split(m.group(0))[1].split("\n\n")[0]
            self.assertRegex(body, r"\[p\d+\]")

    def test_changes_and_go_to_market_sections(self):
        for s in ("React to competitors that changed their message", "A different first step", "A free option exists", "Angle 1", "What this does not tell you"):
            self.assertIn(s, self.t)

    def test_every_move_leaves_the_decision_to_a_person(self):
        self.assertIn("A product marketer accepts, changes or drops each one", self.t)
        self.assertIn("A person confirms", self.t)

    def test_nothing_read_gives_no_moves(self):
        from productmarketing import moves, messaging
        ctx = messaging.analyze(DATA, NOW)
        empty = {"as_of": "2026-11-24", "competitors": {}}
        self.assertIn("nothing to base moves on", moves.build(ctx, empty, {}, {"everyone": [], "n": 0}, {}, watch.tag_claims))


class Extractor(unittest.TestCase):
    def test_customer_names_skip_headlines_and_social_icons(self):
        p = {"alts": ["Allianz logo", "A global biotech company replaces Informatica IDQ and scales data quality", "Instagram", "Atlas Capital"], "headings": []}
        self.assertEqual(X.customers(p, "Ataccama"), ["Allianz", "Atlas Capital"])

    def test_the_sites_own_name_is_not_a_customer(self):
        self.assertEqual(X.customers({"alts": ["Ataccama logo", "Pinecrest Health"]}, "Ataccama"), ["Pinecrest Health"])

    def test_bare_numbers_are_not_claims(self):
        p = {"headings": [("h2", "80+")], "texts": ["Over 150 connectors for every system you run today."]}
        self.assertEqual(X.claims(p), ["Over 150 connectors for every system you run today."])

    def test_feed_link_is_found_in_the_page(self):
        self.assertEqual(X.feed_link('<head><link rel="alternate" type="application/rss+xml" href="/blog/rss.xml"></head>'), "/blog/rss.xml")
        self.assertIsNone(X.feed_link("<head></head>"))

    def test_unreachable_pricing_page_is_not_reported_as_no_price(self):
        import tempfile
        with tempfile.TemporaryDirectory() as out:
            watch.run(DATA, DATA / "market" / "competitor-sites.csv", out, NOW, folder=DATA / "market" / "sites-previous")
            self.assertIn("no pricing page found at the address listed", (Path(out) / "competitor-watch.md").read_text(encoding="utf-8"))
