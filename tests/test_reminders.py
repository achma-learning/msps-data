"""Dated reminders: the files are readable, each opens once, a missed week is caught up. No network."""
import datetime, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import reminders as rm  # noqa: E402

D = datetime.date


class Reminders(unittest.TestCase):
    def test_files(self):
        got = [rm.read(p) for p in rm.FOLDER.glob("*.md")]
        self.assertGreater(len(got), 3)
        for r in got:
            rm.last_due(r["due"], D(2028, 2, 29))
            self.assertTrue(r["body"].strip())
        self.assertEqual(len({r["title"] for r in got}), len(got))

    def test_when(self):
        yearly, once = {"title": "Y", "due": "10-15", "who": "agent"}, {"title": "O", "due": "2027-02-01", "who": "owner"}
        opens = lambda day, seen=(): [r["title"] for r in rm.to_open([yearly, once], set(seen), day)]
        self.assertEqual(opens(D(2027, 1, 1)), [])               # October is too far, February not yet
        self.assertEqual(opens(D(2027, 2, 2)), ["O (2027)"])
        self.assertEqual(opens(D(2027, 2, 9), ["O (2027)"]), [])
        self.assertEqual(opens(D(2028, 2, 1)), [])               # once means once
        self.assertEqual(opens(D(2027, 12, 1)), ["Y (2027)"])    # weeks missed, caught up
        self.assertEqual(opens(D(2028, 10, 17), ["Y (2027)"]), ["Y (2028)"])

    def test_a_december_date_is_caught_up_in_january(self):
        r = {"title": "Z", "due": "12-20", "who": "agent"}
        self.assertEqual(rm.to_open([r], set(), D(2028, 1, 4))[0]["title"], "Z (2027)")


if __name__ == "__main__":
    unittest.main()
