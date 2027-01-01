"""manual-assistance.txt: open tasks on top, finished ones under « DONE », newest day first."""
import re
import unittest
from pathlib import Path

TEXT = (Path(__file__).resolve().parent.parent / "manual-assistance.txt").read_text(encoding="utf-8")


class TestManualAssistance(unittest.TestCase):
    def setUp(self):
        self.open, self.done = TEXT.split("\nDONE: nothing to do below this line\n")

    def test_open_tasks_first(self):
        self.assertNotRegex(self.open, r"(?m)^(DONE|CLOSED) \d")
        self.assertNotRegex(self.done, r"(?m)^(TODO|PAUSED)\b")

    def test_finished_by_date_newest_first(self):
        days = re.findall(r"(?m)^## (\d{4}-\d\d-\d\d)$", self.done)
        self.assertEqual(days, sorted(set(days), reverse=True))
        day = None
        for line in self.done.splitlines():
            if m := re.match(r"## (\d{4}-\d\d-\d\d)$", line):
                day = m[1]
            elif m := re.match(r"(?:DONE|CLOSED) (\d{4}-\d\d-\d\d)", line):
                self.assertEqual(m[1], day, line[:80])


if __name__ == "__main__":
    unittest.main()
