"""Regression tests for coverage using the real CLI and a disposable vault."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VALIDATOR = Path(__file__).with_name("validate_cards.py")


class CoverageRegression(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.theme = self.root / "fixture"
        self.cards = self.theme / "知识点"
        self.cards.mkdir(parents=True)
        self.timeline = self.theme / "fixture-叙事时间线总图.md"

    def write_timeline(self, *nodes):
        self.timeline.write_text("\n".join([
            "# fixture", "```mermaid", "timeline", *nodes, "```", ""
        ]), encoding="utf-8")

    def add_card(self, filename, year, figure, achievement):
        (self.cards / (filename + ".md")).write_text(
            f"---\nyear: {year}\nfigure: {figure}\nachievement: {achievement}\n---\n",
            encoding="utf-8",
        )

    def run_cli(self, strict=True):
        cmd = [sys.executable, "-B", str(VALIDATOR), "--root", str(self.root),
               "--theme", "fixture", "--coverage"]
        if strict:
            cmd.append("--require-full")
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                              env=dict(os.environ, PYTHONIOENCODING="utf-8"), check=False)

    def assert_coverage(self, result, rate, exit_code):
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        self.assertIn(f"覆盖率 {rate}%", result.stdout)

    def test_same_person_distinct_achievements(self):
        self.write_timeline("2001 : Lin · rain gauge", "2002 : Lin · bridge model")
        self.add_card("rain", "2001", "Lin", "rain gauge")
        self.assert_coverage(self.run_cli(), "50.0", 1)
        self.add_card("bridge", "2002", "Lin", "bridge model")
        self.assert_coverage(self.run_cli(), "100.0", 0)

    def test_same_year_same_person_distinct_achievements(self):
        self.write_timeline("2001 : Lin · model", "2001 : Lin · bridge model")
        self.add_card("bridge", "2001", "Lin", "bridge model")
        self.assert_coverage(self.run_cli(), "50.0", 1)

    def test_year_mismatch(self):
        self.write_timeline("2002 : Lin · bridge model")
        self.add_card("wrong-year", "2001", "Lin", "bridge model")
        self.assert_coverage(self.run_cli(), "0.0", 1)

    def test_other_person_same_achievement(self):
        self.write_timeline("2001 : Lin · model")
        self.add_card("other", "2001", "Chen", "model")
        self.assert_coverage(self.run_cli(), "0.0", 1)

    def test_normalization(self):
        self.write_timeline("2001−2002 : Lin · Bridge model")
        self.add_card("bridge", "2001-2002", "Ｌｉｎ", "bridge  model")
        self.assert_coverage(self.run_cli(), "100.0", 0)

    def test_empty_timeline_is_not_full(self):
        self.write_timeline()
        self.assert_coverage(self.run_cli(), "0.0", 1)

    def test_missing_fields_and_non_strict_report(self):
        self.write_timeline("2001 : Lin · model")
        self.add_card("no-year", "", "Lin", "model")
        self.add_card("no-achievement", "2001", "Lin", "")
        self.assert_coverage(self.run_cli(), "0.0", 1)
        self.assert_coverage(self.run_cli(strict=False), "0.0", 0)


if __name__ == "__main__":
    unittest.main()
