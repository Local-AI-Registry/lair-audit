"""One catalog of aesthetic product, device and rewards-programme brands.

Used by build.py (which brands patients see on Google listings) and shelf.py (which brands each
practice lists on its website and listing: the shelf census). Keep regexes here, not in callers,
so a brand added once is matched everywhere.

Each entry: name, regex (searched in lower-case text), category, manufacturer, and the brand's
entity id in the Marga registry (p5-studio data/entities.json) where Marga tracks it, so a census
can be joined to Marga's brand reads later. None means Marga does not track that brand yet.

A match means a practice NAMES the brand, which is evidence it offers it, not proof of volume.
"""
from __future__ import annotations

import re

# category ids, in the order reports list them
CATEGORIES = {
    "toxin": "Neuromodulator",
    "filler": "Hyaluronic acid filler",
    "biostimulator": "Biostimulator",
    "skin_booster": "Skin booster",
    "fat": "Injectable fat reduction",
    "body": "Body contouring device",
    "energy": "Energy device",
    "facial": "Facial device",
    "rx": "Prescription aesthetic",
    "weight": "Medical weight loss",
    "rewards": "Patient rewards programme",
}

# (name, regex, category, manufacturer, marga entity id)
CATALOG = [
    # neuromodulators
    ("Botox", r"\bbotox", "toxin", "AbbVie", "BRAND_BOTOX"),
    ("Dysport", r"dysport", "toxin", "Galderma", "BRAND_DYSPORT"),
    ("Xeomin", r"xeomin", "toxin", "Merz", "BRAND_XEOMIN"),
    ("Jeuveau", r"jeuveau|newtox", "toxin", "Evolus", "BRAND_JEUVEAU"),
    ("Daxxify", r"daxx", "toxin", "Crown Laboratories", "BRAND_DAXXIFY"),
    ("Letybo", r"letybo", "toxin", "Hugel", "BRAND_LETYBO"),
    ("Relfydess", r"relfydess", "toxin", "Galderma", None),
    # hyaluronic acid fillers
    ("Juvederm", r"juv[eé]derm|\bvoluma\b|\bvolbella\b|\bvollure\b|\bvolux\b", "filler", "AbbVie", "BRAND_JUVEDERM"),
    ("Restylane", r"restylane|\bkysse\b|\bdefyne\b|\brefyne\b", "filler", "Galderma", "BRAND_RESTYLANE"),
    ("RHA", r"\brha\b", "filler", "Crown Laboratories", None),
    ("Revanesse", r"revanesse", "filler", "Prollenium", None),
    ("Evolysse", r"evolysse", "filler", "Evolus", None),
    ("Belotero", r"belotero", "filler", "Merz", None),
    # biostimulators and skin boosters
    ("Sculptra", r"sculptra", "biostimulator", "Galderma", None),
    ("Radiesse", r"radiesse", "biostimulator", "Merz", None),
    ("HArmonyCa", r"harmonyca", "biostimulator", "AbbVie", None),
    ("Renuva", r"renuva", "biostimulator", "MTF Biologics", None),
    ("SkinVive", r"skin ?vive", "skin_booster", "AbbVie", "BRAND_SKINVIVE"),
    ("PDRN / polynucleotides", r"\bpdrn\b|polynucleotide|salmon (?:dna|sperm)", "skin_booster", None, None),
    ("Exosomes", r"exosome", "skin_booster", None, None),
    ("Kybella", r"kybella", "fat", "AbbVie", None),
    # body and energy devices
    ("CoolSculpting", r"cool ?sculpt", "body", "AbbVie", "BRAND_COOLSCULPTING"),
    ("Emsculpt", r"emsculpt", "body", "BTL", "BRAND_EMSCULPT"),
    ("truSculpt", r"tru ?sculpt", "body", "Cutera", "BRAND_TRUSCULPT"),
    ("SculpSure", r"sculpsure", "body", "Cutera", None),
    ("Morpheus8", r"\bmorpheus", "energy", "InMode", None),
    ("Halo", r"\bhalo (?:laser|tribrid)|sciton halo|\bhalo®", "energy", "Sciton", "BRAND_HALO"),
    ("Moxi", r"\bmoxi\b", "energy", "Sciton", "BRAND_MOXI"),
    ("BBL", r"broadband light|forever young bbl|bbl hero|\bbbl photofacial", "energy", "Sciton", None),
    ("Profound RF", r"profound ?rf|candela profound", "energy", "Candela", "BRAND_PROFOUND"),
    ("AviClear", r"aviclear", "energy", "Cutera", "BRAND_AVICLEAR"),
    ("Clear + Brilliant", r"clear ?(?:\+|and|&) ?brilliant", "energy", "Solta Medical", None),
    ("Fraxel", r"fraxel", "energy", "Solta Medical", None),
    ("Thermage", r"thermage", "energy", "Solta Medical", None),
    ("Ultherapy", r"ultherapy", "energy", "Merz", None),
    ("Sofwave", r"sofwave", "energy", "Sofwave", None),
    ("HydraFacial", r"hydra ?facial", "facial", "BeautyHealth", None),
    ("DiamondGlow", r"diamond ?glow", "facial", "AbbVie", None),
    # prescription aesthetics and weight loss
    ("Latisse", r"latisse", "rx", "AbbVie", "BRAND_LATISSE"),
    ("Upneeq", r"upneeq", "rx", "RVL Pharmaceuticals", "BRAND_UPNEEQ"),
    ("Emrosi", r"emrosi", "rx", "Journey Medical", "BRAND_EMROSI"),
    ("GLP-1", r"semaglut|tirzepat|wegovy|ozempic|mounjaro|zepbound", "weight", None, None),
    # manufacturer rewards programmes (lock-in for the practice and the patient)
    ("Allē", r"all[eē]\.com|\ballē\b|\balle (?:rewards|points|members?(?:hip)?|app|loyalty)|join all[eē]\b|brilliant distinctions", "rewards", "AbbVie", None),
    ("Aspire", r"aspire (?:galderma )?rewards|galderma aspire|aspirerewards", "rewards", "Galderma", None),
    ("Evolus Rewards", r"evolus rewards", "rewards", "Evolus", None),
    ("Xperience+", r"xperience ?\+|merz (?:aesthetics )?xperience", "rewards", "Merz", None),
]

_RX = [(n, re.compile(rx), c, m, g) for n, rx, c, m, g in CATALOG]
BY_NAME = {n: {"name": n, "rx": rx, "cat": c, "maker": m, "marga": g} for n, rx, c, m, g in CATALOG}

# Injectable categories a manufacturer can bundle across (what a practice gives up when it switches)
BUNDLE_CATS = ("toxin", "filler", "biostimulator", "skin_booster", "fat", "body", "facial", "rx")


def rx(name: str) -> str:
    """The regex for a catalog brand, for callers that keep their own (name, regex) lists."""
    return BY_NAME[name]["rx"]


def find(text: str, snip: int = 60) -> dict[str, str]:
    """Brands named in a text -> a short snippet around the first match (for checking, never stored at length)."""
    t = (text or "").lower()
    out = {}
    for name, r, _c, _m, _g in _RX:
        m = r.search(t)
        if m:
            a, b = max(0, m.start() - snip), min(len(t), m.end() + snip)
            out[name] = re.sub(r"\s+", " ", t[a:b]).strip()
    return out


def suites(names) -> dict[str, list[str]]:
    """Per manufacturer, the bundle categories a practice carries from it (e.g. AbbVie: toxin, filler, body)."""
    by = {}
    for n in names:
        b = BY_NAME.get(n)
        if b and b["maker"] and b["cat"] in BUNDLE_CATS:
            by.setdefault(b["maker"], set()).add(b["cat"])
    return {m: sorted(c, key=BUNDLE_CATS.index) for m, c in sorted(by.items())}
