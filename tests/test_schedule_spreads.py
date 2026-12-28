"""Display-only spread data tests. No scoring or double-down rules."""

import csv
import io
import unittest

from scripts.build_schedule import build_schedule


class ScheduleSpreadTests(unittest.TestCase):
    def build_game(self, spread=None, include_column=True):
        row = {
            "game_id": "2026_01_DAL_PHI",
            "season": "2026",
            "game_type": "REG",
            "week": "1",
            "gameday": "2026-09-10",
            "weekday": "Thursday",
            "gametime": "20:20",
            "away_team": "DAL",
            "home_team": "PHI",
        }

        if include_column:
            row["spread_line"] = spread

        output = io.StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=list(row),
        )
        writer.writeheader()
        writer.writerow(row)

        schedule = build_schedule(
            output.getvalue(),
            season=2026,
            generated_at="2026-12-28T16:00:00Z",
        )

        return schedule["weeks"]["1"][0]

    def test_preserves_positive_source_spread(self):
        self.assertEqual(
            4.5,
            self.build_game("4.5")["spreadLine"],
        )

    def test_preserves_negative_source_spread(self):
        self.assertEqual(
            -3.5,
            self.build_game("-3.5")["spreadLine"],
        )

    def test_zero_is_not_treated_as_missing(self):
        self.assertEqual(
            0,
            self.build_game("0")["spreadLine"],
        )

    def test_blank_spread_is_null(self):
        self.assertIsNone(
            self.build_game("")["spreadLine"],
        )

    def test_missing_spread_column_is_allowed(self):
        self.assertIsNone(
            self.build_game(include_column=False)["spreadLine"],
        )

    def test_invalid_spreads_do_not_break_schedule(self):
        for value in ("NA", "NaN", "Infinity", "-Infinity", "bad"):
            with self.subTest(value=value):
                self.assertIsNone(
                    self.build_game(value)["spreadLine"],
                )

    def test_existing_schedule_fields_are_unchanged(self):
        with_spread = self.build_game("4.5")
        without_spread = self.build_game(
            include_column=False,
        )

        with_spread.pop("spreadLine", None)
        without_spread.pop("spreadLine", None)

        self.assertEqual(
            without_spread,
            with_spread,
        )


if __name__ == "__main__":
    unittest.main()
