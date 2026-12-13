import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from productmarketing import battlecards, check, cli, decisions, fieldguides, messaging, onesheets, personas, playbook, proofs

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "sample-data"
TODAY = date(2026, 11, 24)      # p6 is expired, p1 to p3 expire soon
EARLY = date(2026, 9, 15)       # every sample proof point is usable


def ctx_for(as_of=TODAY, data=DATA):
    c = messaging.analyze(data, as_of)
    c["statement_parts"] = messaging.statement_parts(c)
    return c


class Battlecards(unittest.TestCase):
    def test_record_against_the_competitor_matches_the_deals(self):
        c = ctx_for()
        lost = [d for d in c["deals"] if d["outcome"] == "lost"]
        n = sum(1 for d in lost if d["competitor"] == "Clearline Data")
        text = battlecards.build(c, next(x for x in c["competitors"] if x["name"] == "Clearline Data"))
        self.assertIn(f"Lost deals naming them: {n} of {len(lost)} lost deals", text)

    def test_shared_claims_are_not_listed_as_differences(self):
        c = ctx_for()
        text = battlecards.build(c, next(x for x in c["competitors"] if x["name"] == "Clearline Data"))
        diff = text.split("## Where we differ")[1].split("## Claims both of us make")[0]
        self.assertNotIn("Set up in under two weeks", diff)
        self.assertIn("Set up in under two weeks", text.split("## Claims both of us make")[1])

    def test_only_usable_proof_is_offered(self):
        text = battlecards.build(ctx_for(), ctx_for()["competitors"][0])
        self.assertNotIn("[p6]", text)
        self.assertIn("[p5]", text)

    def test_strengths_and_handling_are_never_invented(self):
        c = ctx_for()
        with_s = battlecards.build(c, next(x for x in c["competitors"] if x["name"] == "Clearline Data"))
        without = battlecards.build(c, next(x for x in c["competitors"] if x["name"] == "Purestream"))
        self.assertIn("quick to start", with_s)
        self.assertIn("[MISSING: what buyers say they do well", without)
        for t in (with_s, without):
            self.assertIn("[MISSING: how to position when they come up", t)
            self.assertIn("Internal use only", t)

    def test_one_page_per_tracked_competitor(self):
        self.assertEqual(set(battlecards.build_all(ctx_for())), {"clearline-data", "datavault-pro", "purestream"})


class FieldGuides(unittest.TestCase):
    def test_guide_has_the_evidence_and_leaves_the_words_open(self):
        c = ctx_for()
        p = next(x for x in c["personas"] if x["name"] == "Analytics leader")
        t = fieldguides.build(c, p)
        for h in ("## Who they are", "## What hurts", "## What to lead with", "## Proof you can use", "## Objections you will hear", "## What to say"):
            self.assertIn(h, t)
        self.assertIn("reports do not match", t)
        self.assertIn("[MISSING: one sentence for this persona", t)
        self.assertNotIn("[p6]", t)

    def test_a_persona_with_no_evidence_is_flagged(self):
        c = ctx_for()
        ghost = personas.build(dict(personas=[dict(name="Ghost", titles=["Chief Ghost"])]), [], [], [], [], {})[0]
        t = fieldguides.build(c, ghost)
        self.assertIn("[MISSING] no interviews with this persona yet", t)
        self.assertIn("[MISSING] no pillar answers this persona's pains yet", t)


class OneSheets(unittest.TestCase):
    def sheet(self, as_of=TODAY):
        c = ctx_for(as_of)
        return c, onesheets.build(c, next(x for x in c["personas"] if x["name"] == "Data leader"))

    def test_the_external_body_carries_no_internal_research(self):
        _, t = self.sheet()
        body = t.split(onesheets.NOTES)[0]
        self.assertNotRegex(body, r"(?i)interview|win/loss|lost deal")
        self.assertIn("Buyers describe the problem", t.split(onesheets.NOTES)[1])

    def test_only_usable_proof_appears(self):
        c, t = self.sheet()
        for pid in __import__("re").findall(r"\[(p\d+)\]", t):
            self.assertEqual(c["proofs"][pid]["state"], "valid")

    def test_expiring_proof_is_called_out_for_the_writer(self):
        _, t = self.sheet()
        self.assertIn("expiring within 60 days", t)

    def test_asset_check_blocks_unfinished_unusable_and_internal(self):
        c, t = self.sheet()
        prof = messaging.load_profile(DATA / "company" / "product-profile.json")
        res = check.check_asset(t, prof, c["proofs"])
        self.assertTrue(any("[MISSING] slots" in m for _, m in res))
        done = (t.replace("[MISSING: headline, written by a person]", "One record per customer.")
                 .replace("[MISSING: one or two sentences in the buyer's own words]", "Your reports disagree.")
                 .replace("[MISSING: an approved customer quote]", "Quote approved by the customer.")
                 .replace("[MISSING: call to action]", "Book a demo."))
        self.assertEqual([m for l, m in check.check_asset(done, prof, c["proofs"]) if l == "FAIL"], [])
        self.assertTrue(any("p6" in m and "expired" in m for _, m in check.check_asset(done + "\n- extra [p6]\n", prof, c["proofs"])))
        self.assertTrue(any("not in the register" in m for _, m in check.check_asset(done + "\n- extra [p99]\n", prof, c["proofs"])))
        bad = done.replace("One record per customer.", "Our interviews show one record per customer.")
        self.assertTrue(any("internal research" in m for _, m in check.check_asset(bad, prof, c["proofs"])))
        bad = done.replace("One record per customer.", "A revolutionary single record.")
        self.assertTrue(any("revolutionary" in m for _, m in check.check_asset(bad, prof, c["proofs"])))



class Playbook(unittest.TestCase):
    def test_lists_confirmed_segments_and_points_to_the_other_documents(self):
        t = playbook.build(ctx_for())
        self.assertIn("Retail, 1000-10000 (confirmed by", t)
        self.assertIn("battlecards/clearline-data.md", t)
        self.assertIn("field-guides/data-leader.md", t)
        self.assertIn("Response: [MISSING", t)
        self.assertIn("not proof of fit", t)

    def test_draft_icp_is_stated_not_hidden(self):
        with tempfile.TemporaryDirectory() as d:
            data = Path(d) / "data"
            shutil.copytree(DATA, data)
            decisions.path(data).unlink()
            self.assertIn("[MISSING] the ideal customer profile is not confirmed", playbook.build(ctx_for(data=data)))


class Build(unittest.TestCase):
    def test_build_writes_every_asset_and_is_deterministic(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            cli.build(DATA, a, TODAY)
            cli.build(DATA, b, TODAY)
            fa = sorted(p.relative_to(a).as_posix() for p in Path(a).rglob("*") if p.is_file())
            self.assertEqual(fa, sorted(p.relative_to(b).as_posix() for p in Path(b).rglob("*") if p.is_file()))
            for need in ("battlecards/clearline-data.md", "field-guides/data-leader.md", "one-sheets/finance-leader.md", "pitch-decks/data-leader.md", "playbook-outline.md",
                         "positioning-and-messaging.md", "positioning.json", "brand-profile.json"):
                self.assertIn(need, fa)
            for rel in fa:
                self.assertEqual((Path(a) / rel).read_text(), (Path(b) / rel).read_text(), rel)

    def test_single_asset_commands_write_only_that_asset(self):
        for cmd, folder_or_file in (("battlecards", "battlecards"), ("fieldguides", "field-guides"), ("onesheets", "one-sheets"), ("playbook", "playbook-outline.md")):
            with tempfile.TemporaryDirectory() as d:
                self.assertEqual(cli.main([cmd, "--data", str(DATA), "--out-dir", d, "--as-of", "2026-11-24"]), 0)
                top = {p.relative_to(d).parts[0] for p in Path(d).rglob("*") if p.is_file()}
                self.assertEqual(top, {folder_or_file}, cmd)

    def test_check_asset_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            cli.build(DATA, d, TODAY)
            self.assertEqual(cli.main(["check-asset", str(Path(d) / "one-sheets" / "data-leader.md"), "--data", str(DATA), "--as-of", "2026-11-24"]), 1)


if __name__ == "__main__":
    unittest.main()


class Decks(unittest.TestCase):
    def test_deck_has_nine_slides_and_leaves_the_words_to_a_person(self):
        from productmarketing import decks
        c = ctx_for()
        t = decks.build(c, c["personas"][0])
        self.assertEqual(t.count("## Slide "), 9)
        self.assertIn("[MISSING: written by a person]", t)
        self.assertIn("[MISSING: an approved customer story or quote]", t)

    def test_deck_uses_only_proof_usable_today(self):
        from productmarketing import decks
        c = ctx_for()
        for p in c["personas"]:
            t = decks.build(c, p)
            import re
            for pid in re.findall(r"\[(p\d+)\]", t):
                self.assertEqual(c["proofs"][pid]["state"], "valid", pid)

    def test_decks_command_writes_only_decks(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(cli.main(["decks", "--data", str(DATA), "--out-dir", d, "--as-of", "2026-11-24"]), 0)
            self.assertEqual({p.relative_to(d).parts[0] for p in Path(d).rglob("*") if p.is_file()}, {"pitch-decks"})
