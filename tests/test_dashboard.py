import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree.ElementTree import tostring

from profile_dashboard import activity, collect, config, readme, render, validate


def fixture():
    return {
        "source": "github", "fetched_at": "2026-12-16T08:00:00+00:00", "stale": True, "error": None,
        "data": {
            "public_repositories": 1,
            "repositories": [{
                "name": "demo", "nameWithOwner": "notharshagithub/demo",
                "pushedAt": "2026-12-16T01:02:00Z",
                "languages": {"edges": [{"node": {"name": "Python"}, "size": 100}]},
            }],
            "activity": {
                "totalCommitContributions": 7, "totalPullRequestContributions": 1,
                "totalPullRequestReviewContributions": 1, "totalIssueContributions": 0,
                "contributionCalendar": {"totalContributions": 9, "weeks": [
                    {"contributionDays": [
                        {"date": "2026-12-13", "contributionCount": 4, "weekday": 0},
                        {"date": "2026-12-14", "contributionCount": 0, "weekday": 1},
                        {"date": "2026-12-15", "contributionCount": 3, "weekday": 2},
                        {"date": "2026-12-16", "contributionCount": 2, "weekday": 3},
                    ]}
                ]},
            },
        },
    }


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(config.ROOT / "config", self.root / "config")
        self.settings = config.load(self.root)

    def write_config(self, name, value):
        (self.root / "config" / f"{name}.json").write_text(json.dumps(value))

    def build(self, snapshots):
        weeks = render.render(self.root, self.settings, snapshots)
        readme.write(self.root, self.settings, snapshots, bool(weeks))
        validate.check(self.root, self.settings["profile"]["portfolio"])

    def test_config_and_verified_contribution_states(self):
        self.assertEqual(
            [c["status"] for c in self.settings["contributions"]],
            ["Merged", "Merged", "Open", "Closed without merge"],
        )
        self.assertIn("Spring Boot", self.settings["skills"]["Backend & APIs"])
        self.assertIn("C++", self.settings["skills"]["Languages"])

    def test_duplicate_project_ids_and_invalid_repo(self):
        projects = self.settings["projects"]
        for changed in (projects + projects[:1], [{**projects[0], "repo": "../oops"}]):
            self.write_config("projects", changed)
            with self.assertRaises(ValueError):
                config.load(self.root)

    def test_duplicate_and_forbidden_skills(self):
        for skill in ("java", "AWS Lambda"):
            self.write_config("skills", {"Languages": ["Java", skill]})
            with self.assertRaises(ValueError):
                config.load(self.root)

    def test_no_snapshot_and_required_links(self):
        self.build({name: collect.cached(self.root / "data", name)
                    for name in ("github", "codeforces", "leetcode")})
        document = (self.root / "README.md").read_text()
        for part in ("portfolio-new-psi-snowy-30", "linkedin.com", "AETHER", "Signal", "mac-dock"):
            self.assertIn(part, document)
        for removed in ("TaskBoard", "devops-final", "Recent pushes", "External contributions",
                        "Competitive programming", "LeetCode", "Codeforces"):
            self.assertNotIn(removed, document)
        self.assertNotIn("snake.gif", document)
        for name in ("leetcode", "codeforces"):
            svg = (self.root / "generated" / f"{name}.svg").read_text()
            self.assertIn("Stats unavailable", svg)
        self.assertFalse((self.root / "generated/snake.gif").exists())

    def test_fixture_build_calendar_recency_and_missing_values(self):
        leetcode = {"source": "leetcode", "fetched_at": "2026-12-16", "stale": True, "error": None,
                    "data": {"solved_total": 42, "easy": None, "medium": 20, "hard": 0}}
        cf = {"source": "codeforces", "fetched_at": "2026-12-16", "stale": False, "error": None,
              "data": {"rating": 851, "history": [{"rating": 790}, {"rating": 851}]}}
        self.build({"github": fixture(), "leetcode": leetcode, "codeforces": cf})
        svg = (self.root / "generated/leetcode.svg").read_text()
        self.assertIn("CACHED 2026-12-16 UTC", svg)
        self.assertIn(">—</text>", svg)
        self.assertEqual(svg.count(">0</text>"), 1)
        self.assertIn("demo", (self.root / "generated/recent.svg").read_text())
        self.assertIn("2 day longest", (self.root / "README.md").read_text())
        self.assertTrue((self.root / "generated/snake.gif").read_bytes().startswith(b"GIF89a"))
        self.assertIn("<polyline", (self.root / "generated/codeforces.svg").read_text())

    def test_streak_counters_and_gap(self):
        calendar = fixture()["data"]["activity"]["contributionCalendar"]
        stats = activity.contribution_stats(calendar)
        self.assertEqual((stats["current"], stats["longest"]), (2, 2))
        self.assertEqual(stats["busiest"][1], 4)

    def test_stale_and_empty_snapshots_on_failure(self):
        directory = self.root / "data"
        with patch.object(collect, "codeforces", side_effect=ValueError("private reply")):
            first = collect.snapshot(directory, "codeforces", lambda: collect.codeforces("demo"), True)
        self.assertEqual(first["data"], {})
        previous = fixture()
        collect.write_json(directory / "live/github.json", previous)
        with patch.object(collect, "github", side_effect=OSError("private reply")):
            stale = collect.snapshot(directory, "github", lambda: collect.github("demo"), True)
        self.assertTrue(stale["stale"])
        self.assertEqual(previous["data"], stale["data"])
        self.assertNotIn("private reply", json.dumps(stale))

    def test_codeforces_rate_spacing(self):
        with (patch.object(collect, "request", side_effect=[
            {"status": "OK", "result": [{"rating": 840}]},
            {"status": "OK", "result": [{"newRating": 840, "ratingUpdateTimeSeconds": 10}]},
        ]) as request, patch.object(collect.time, "sleep") as sleep):
            data = collect.codeforces("_harsha")
        sleep.assert_called_once_with(2)
        self.assertEqual(data["contest_count"], 1)
        self.assertTrue(all(call.kwargs["minimum_delay"] == 2 for call in request.call_args_list))

    def test_svg_escapes_untrusted_text_and_blocks_network_elements(self):
        card = render.Card(self.settings["design"], "Test <title>", 130)
        card.text('<script>alert("hello")</script>', 10, 70)
        self.assertIn("&lt;script&gt;", tostring(card.svg, encoding="unicode"))
        self.build({name: collect.cached(self.root / "data", name)
                    for name in ("github", "codeforces", "leetcode")})
        card.shape("image", href="https://example.com/pixel")
        card.write(self.root / "generated/bad.svg")
        with self.assertRaises(ValueError):
            validate.check(self.root, self.settings["profile"]["portfolio"])

    def test_credential_patterns(self):
        token = "gh" + "p_" + "x" * 29
        self.assertIsNotNone(validate.SECRET.search(token))

    def test_text_contrast(self):
        design = self.settings["design"]
        def luminance(color):
            rgb = [int(color[i:i + 2], 16) / 255 for i in range(1, 6, 2)]
            channels = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb]
            return sum(v * weight for v, weight in zip(channels, (.2126, .7152, .0722)))
        for token in ("ink", "secondary", "muted", "mint", "blue", "violet", "rose", "gold"):
            ratio = (luminance(design[token]) + .05) / (luminance(design["raised"]) + .05)
            self.assertGreater(ratio, 4.5)


if __name__ == "__main__":
    unittest.main()
