#!/usr/bin/env python3
"""Merge extracted links (JSONL from extract_links.py) into data/documents.yml.

Usage: python3 scripts/make_catalogue.py links.jsonl [more.jsonl ...]

- Key = official URL. Existing entries are NEVER overwritten (manual edits win);
  only new URLs are appended, with auto-guessed `theme` and `type`.
- Fix wrong guesses by hand in data/documents.yml.
"""
import json, re, sys, unicodedata
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "data" / "documents.yml"

def norm(s):  # lowercase, no accents
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

# first match wins — order matters (specific before generic)
LEGAL_TYPES = [("Loi / Dahir", r"^(la )?loi|^dahir|loi-cadre|^loi "), ("Décret", r"^decret"), ("Arrêté", r"^arrete"),
               ("Décision", r"^decision"), ("Circulaire", r"^circulaire"), ("Procédure", r"^procedure")]

THEMES = [
    ("toxicologie", r"intoxic|toxico|toxi-infection|morsure|piqure|serpent|scorpion|anti ?poison|pharmacovigilance|produits chimiques|monoxyde|تسمم|الزئبق|الرصاص|الفطريات"),
    ("statistiques", r"chiffres|comptes nationaux|enpsf|\bodd|population cible|iniquit|panel|fichier excel|enquete nationale sur la (population|sante)|indicateurs (regionaux|multiples)"),
    ("infectieux", r"vih|sida|tubercul|\btb\b|hepatit|hvc|covid|sars|dipht|rougeole|vallee du rift|lepr|syphilis|aes\b|exposition au sang|antiretro|antimicrob|epidem|prelevement|grippe|\bira\b|vaccin|bulletin|veille"),
    ("mere-enfant", r"enfant|nouveau-ne|grossesse|planification familiale|infertilit|reproducti|adolescent|jeunes|circoncision|psychomoteur|scolaire|pediatr|maternel|naissance|autisme|surdite|femmes"),
    ("mnt", r"cardio|hta|hypertension|avc|\bsca\b|cancer|diabet|tabag|non transmissible|mnt|raa|rhumatism|dialyse|hemodialyse|tabac|personnes agees"),
    ("addictologie-sante-mentale", r"addict|drogue|overdose|methadone|mentale|psychiatr"),
    ("urgences", r"urgence"),
    ("nutrition", r"nutrition|alimentaire"),
    ("pharmacie", r"medicament|pharmac|remboursab|officine"),
    ("infectieux", r"corona|monkeypox|variole"),
    ("organisation", r"referen|strategie sectorielle|cooperation|infrastructure|construction|environnement|fonds mondial|laboratoire|biologie|haj|pelerin|migrants|genre|droits humains|rapport|ressources humaines|actes"),
]
TYPES = [
    ("Revue", r"^revue toxicologie maroc"),
    ("Affiche / Dépliant", r"affiche|depliant|roll ?up|banderole|brochure|ملصق|مطوية"),
    ("FAQ", r"\bfaq|questions?[- ]et[- ]reponses|tout savoir"),
    ("Logigramme", r"logigramme|algorithme|calculateur"),
    ("Bulletin", r"bulletin|situation epidemiologique|grippe|\bbeh\b|surveillance de la"),
    ("Protocole", r"protocole|gestion des contacts|circulaire"),
    ("Statistiques", r"chiffres|comptes nationaux|fichier excel"),
    ("Enquête / Étude", r"enquete|etude|evaluation|analyse|enpsf"),
    ("Stratégie / Plan", r"strategi|\bplan\b|politique|programme|projet|psnsi|action national"),
    ("Rapport", r"rapport|cooperation"),
    ("Référentiel", r"referen|cadre|paquet minimum|calendrier|carnet"),
    ("Manuel", r"manuel|procedure"),
    ("Guide", r"guide|lignes directrices|prise en charge|directives|modes de vie|prevention des complications|gestion du risque|depistage|droits humains"),
]

def guess(rules, text, default):
    t = norm(text)
    for name, rx in rules:
        if re.search(rx, t):
            return name
    return default

def slug(s, n=60):
    s = re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")
    return s[:n].rstrip("-") or "document"

def entry(x, ids):
    """Catalogue entry of a new link, with guessed `theme` and `type`, and an id that is not in `ids`."""
    base = slug(x["title"]); i, n = base, 2
    while i in ids:
        i, n = f"{base}-{n}", n + 1
    hay = x["title"] + " " + x["source"]
    d = {"id": i, "title": x["title"], "year": x.get("year"),
         "theme": guess(THEMES, hay, "organisation"),
         "type": guess(TYPES, x["title"], "Document"),
         "source": x["source"], "url": x["url"], "source_page": x.get("source_page")}
    if x.get("legal"):  # from a legal-texts source (relevant-website.txt extra=legal)
        d["legal"] = True
        d["theme"] = "reglementation"
        d["type"] = guess(LEGAL_TYPES, x["title"], "Texte juridique")
    if d["type"] in ("Affiche / Dépliant", "Logigramme") or x.get("affiche"):
        d["affiche"] = True  # made to be printed (tag "Affiche"); review short one-pagers by hand
    for k in ("note", "publisher", "mirrors", "snapshot", "affiche", "guides2print"):
        if x.get(k):
            d[k] = x[k]
    return d

def main():
    data = yaml.safe_load(CAT.read_text(encoding="utf-8")) if CAT.exists() else {"documents": []}
    docs = data["documents"]
    by_url = {d.get("url"): d for d in docs}
    ids = {d["id"] for d in docs}
    added = 0
    for f in sys.argv[1:]:
        for line in open(f, encoding="utf-8"):
            x = json.loads(line)
            if x["url"] in by_url:
                continue
            d = entry(x, ids)
            ids.add(d["id"])
            docs.append(d); by_url[x["url"]] = d; added += 1
    CAT.parent.mkdir(exist_ok=True)
    CAT.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    print(f"{added} added, {len(docs)} total -> {CAT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
