"""data/search-words.yml and scripts/search_words.py: one clean list, and words that find health and nothing else."""
import sys, unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import search_words as sw

DATA = sw.load()
GROUPS = DATA["core"] + DATA["topics"]


class Words(unittest.TestCase):
    def test_list_is_complete(self):
        ids = [g["id"] for g in GROUPS]
        self.assertEqual(len(ids), len(set(ids)))
        for g in GROUPS:
            self.assertTrue(g["fr"] and g["ar"], g["id"])
            self.assertTrue(all(sw.re.search("[\u0600-\u06ff]", w) for w in g["ar"]), g["id"])
            for s in g["stems"] + g.get("broad", []):
                self.assertTrue(s == sw.fold(s) or sw.re.search("[\u0600-\u06ff]", s), f"{g['id']}: « {s} » has an accent")

    def test_each_topic_finds_its_own_words(self):
        for t in DATA["topics"]:
            rx = sw.pattern(t["stems"])
            self.assertTrue(any(rx.search(sw.fold(w)) for w in t["fr"]), t["id"])
            self.assertTrue(any(rx.search(sw.fold(w)) for w in t["ar"]), t["id"])

    def test_short_or_common_beginnings_do_not_drift(self):
        rx = sw.pattern(sw.stems(DATA))
        for t in ("Croissance économique", "Prix des équipements sanitaires et plomberie", "Abonnements scolaires",
                  "أسعار السلع", "السلامة الطرقية", "السلطة المحلية", "Liste des ministres", "مسند الطلب"):
            self.assertFalse(rx.search(sw.fold(t)), t)
        topic = {t["id"]: sw.pattern(t["stems"]) for t in DATA["topics"]}
        self.assertFalse(topic["ist"].search("liste du ministre"))
        self.assertTrue(topic["tuberculose"].search(sw.fold("محاربة داء السل")))

    def test_share_of_the_catalogue(self):
        docs = yaml.safe_load((sw.ROOT / "data" / "documents.yml").read_text(encoding="utf-8"))["documents"]
        rx = sw.pattern(sw.stems(DATA, broad=True))
        found = sum(1 for d in docs if rx.search(sw.fold(d.get("title"))))
        self.assertGreater(found / len(docs), 0.8)  # 67 % with the list used until 2026-12-31

    def test_google_query(self):
        self.assertEqual(sw.google(["VIH", "santé publique"]), '(VIH OR "santé publique") site:sante.gov.ma')


if __name__ == "__main__":
    unittest.main()
