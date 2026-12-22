import unittest

from score import score_agent


def runs(answers, repeats=1):
    """answers: {task: (reported in buggy, right bug, reported in clean)}"""
    rows = []
    for task, (buggy, right, clean) in answers.items():
        for run in range(1, repeats + 1):
            base = {"agent": "a", "task": task, "group": task.split("-")[0], "run": str(run)}
            rows.append({**base, "version": "buggy", "reported": buggy, "right_bug": right})
            rows.append({**base, "version": "clean", "reported": clean, "right_bug": "no"})
    return rows


class ScoreTest(unittest.TestCase):
    def test_perfect_agent_solves_every_task(self):
        r = score_agent(runs({"a-1": ("yes", "yes", "no"), "b-1": ("yes", "yes", "no")}))
        self.assertEqual((r["solved"], r["found"], r["false_alarms"]), (2, 1, 0))

    def test_agent_that_always_reports_solves_nothing(self):
        r = score_agent(runs({"a-1": ("yes", "yes", "yes"), "b-1": ("yes", "yes", "yes")}))
        self.assertEqual((r["solved"], r["found"], r["false_alarms"]), (0, 1, 1))

    def test_agent_that_never_reports_solves_nothing(self):
        r = score_agent(runs({"a-1": ("no", "no", "no"), "b-1": ("no", "no", "no")}))
        self.assertEqual((r["solved"], r["found"], r["false_alarms"]), (0, 0, 0))

    def test_wrong_bug_does_not_count(self):
        r = score_agent(runs({"a-1": ("yes", "no", "no")}))
        self.assertEqual((r["solved"], r["found"]), (0, 0))

    def test_score_is_the_average_over_runs(self):
        rows = runs({"a-1": ("yes", "yes", "no")}, repeats=2)
        rows[0]["reported"] = "no"
        self.assertEqual(score_agent(rows)["solved"], 0.5)

    def test_missing_version_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "no row for the clean version"):
            score_agent(runs({"a-1": ("yes", "yes", "no")})[:1])

    def test_duplicate_row_is_an_error(self):
        rows = runs({"a-1": ("yes", "yes", "no")})
        with self.assertRaisesRegex(ValueError, "two rows"):
            score_agent(rows + rows[:1])

    def test_interval_is_repeatable_and_holds_the_score(self):
        rows = runs({f"{g}-{i}": ("yes", "yes" if g in "ab" else "no", "no") for g in "abcd" for i in (1, 2)})
        first, second = score_agent(rows), score_agent(rows)
        self.assertEqual(first, second)
        self.assertLessEqual(first["low"], first["solved"])
        self.assertGreaterEqual(first["high"], first["solved"])

    def test_tasks_with_the_same_bug_move_together(self):
        one = score_agent(runs({f"a-{i}": ("yes", "yes" if i < 5 else "no", "no") for i in range(10)}))
        self.assertEqual((one["low"], one["high"]), (5, 5))


if __name__ == "__main__":
    unittest.main()
