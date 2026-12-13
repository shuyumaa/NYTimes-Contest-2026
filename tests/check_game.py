"""Task 14: cards, rulebook and their text. Run: python -m pytest tests/check_game.py -v

Each test names the rule it guards (the plan's Task 14 and Sean's instruction of 2026-12-10)."""
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT / "game"
DECKS = {"answer": 18, "page": 18, "moment": 18, "seer": 16}
TERMS = ["Static", "Insight", "Memory", "Answer", "Turn", "Climb"]
CHARACTERS = ["Faceless Seer", "Apprentice", "Blank Piece", "Echo Wisp", "Archivist", "Echo Smith", "Obscura Keeper"]


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def tags(name):
    p = Tags()
    p.feed((GAME / name).read_text())
    return p.tags


def read(name):
    return (GAME / name).read_text()


def test_deck_counts():
    cards = [a for t, a in tags("cards.html") if "data-deck" in a and "card" in a.get("class", "").split()]
    for deck, n in DECKS.items():
        faces = [a for a in cards if a["data-deck"] == deck and a.get("data-side") == "face"]
        backs = [a for a in cards if a["data-deck"] == deck and a.get("data-side") == "back"]
        assert len(faces) == n, f"{deck}: {len(faces)} faces, want {n}"
        assert backs, f"{deck}: no card back"


def test_no_svg_and_no_generated_drawings():
    for f in ("cards.html", "rulebook.html"):
        s = read(f).lower()
        assert "<svg" not in s and "data:image/svg" not in s, f"{f} holds SVG"
        assert "<canvas" not in s, f"{f} draws on a canvas"


def test_every_image_is_a_listed_render():
    sources = read("art/SOURCES.md")
    for f in ("cards.html", "rulebook.html"):
        imgs = [a.get("src", "") for t, a in tags(f) if t == "img"]
        assert imgs, f"{f}: no art at all"
        for src in imgs:
            assert src.startswith("art/"), f"{f}: {src} is not in game/art/"
            assert (GAME / src).exists(), f"{f}: {src} missing"
            assert Path(src).name in sources, f"{f}: {src} not listed in art/SOURCES.md"
    for line in re.findall(r"`([^`]+\.png)`\s*\|\s*`([^`]+)`", sources):
        art, src = line
        assert (ROOT / src).exists(), f"SOURCES.md: {art} comes from {src}, which does not exist"
        assert src.startswith("renders/"), f"SOURCES.md: {art} is not from our own tower renders"


def test_character_cards_have_empty_framed_slots():
    slots = [a for t, a in tags("cards.html") if "slot" in a.get("class", "").split()]
    assert slots, "no character art slots"
    for a in slots:
        assert a.get("data-for"), "a slot does not say whose art goes in it"
    named = {a["data-for"] for a in slots}
    for c in ("Faceless Seer", "Echo Wisp"):
        assert c in named, f"no slot for the {c}"
    # an empty slot holds no <img>
    html = read("cards.html")
    for m in re.finditer(r'<div class="slot[^"]*"[^>]*>(.*?)</div>', html, re.S):
        assert "<img" not in m.group(1), "a character slot already holds an image"


def test_moments_hold_a_photo_slot_for_seans_stills():
    html = read("cards.html")
    moments = re.findall(r'data-deck="moment" data-side="face".*?</section>', html, re.S)
    assert len(moments) == DECKS["moment"]
    assert all('class="slot photo"' in m for m in moments), "every Moment needs an empty photo slot"


def test_rulebook_glossary_and_blank_last_page():
    html = read("rulebook.html")
    glossary = re.search(r'<section[^>]*id="glossary".*?</section>', html, re.S)
    assert glossary, "no glossary"
    for term in TERMS:
        assert re.search(rf"<dt>\s*{term}\s*</dt>", glossary.group(0)), f"glossary lacks {term}"
    pages = re.findall(r'<section class="page[^"]*"[^>]*>(.*?)</section>', html, re.S)
    assert pages, "no pages"
    last = re.sub(r"<[^>]+>", " ", pages[-1]).split()
    assert " ".join(last) == "How to Win", f"last page must hold only its title, holds: {' '.join(last)[:80]}"


def test_card_text_is_a_draft_for_sean():
    text = read("card_text.md")
    blocks = re.findall(r"^### .+$", text, re.M)
    assert len(blocks) == sum(DECKS.values()), f"{len(blocks)} cards in card_text.md"
    assert text.count("DRAFT — edit me") == len(blocks), "every card must be marked DRAFT — edit me"


def test_open_licence_fonts_ship_with_the_files():
    css = read("cards.html") + read("rulebook.html")
    fonts = set(re.findall(r"url\(['\"]?(fonts/[^'\")]+)", css))
    assert fonts, "no @font-face"
    for f in fonts:
        assert (GAME / f).exists(), f"{f} missing"
    assert (GAME / "fonts" / "OFL.txt").exists()


@pytest.mark.parametrize("pattern,why", [
    (r"text-transform:\s*uppercase", "no all-caps labels"),
    (r"(?<!repeating-)(linear|radial|conic)-gradient\(", "no gradient washes (hard-stop ruled lines only)"),
    (r"border-radius:\s*(?!0)[\d.]", "no rounded cards"),
    (r"#d97757|#f4f1ea", "no cream + terracotta"),
])
def test_ai_default_bans(pattern, why):
    for f in ("cards.html", "rulebook.html"):
        text = read(f)
        if "border-radius" in pattern:
            # the one circle allowed: the outline of the round Static token on the Seer track
            text = re.sub(r"\.track \.rung i \{[^}]*\}", "", text)
        assert not re.search(pattern, text, re.I), f"{f}: {why}"


def test_pdfs_exist():
    for f in ("cards.pdf", "rulebook.pdf"):
        assert (GAME / f).exists() and (GAME / f).stat().st_size > 20_000, f"{f} not printed"


def test_characters_doc_covers_all_seven():
    doc = (ROOT / "docs" / "characters.md").read_text()
    for c in CHARACTERS:
        assert c in doc, f"characters.md lacks {c}"


def _text(name):
    return re.sub(r"<[^>]+>", " ", read(name))


def test_seer_never_rides_a_lift():
    """Fit ruling 2026-12-13: the tower has no lift and the 140 mm Seer fits no floor (80 mm clear, Ø33 sockets).
    It stays on its throne; its climb is its reach, kept on the Seer track."""
    for name in ("card_text.md", "rulebook.html", "cards.html"):
        assert not re.search(r"\b(the|its|a) lift\b", _text(name), re.I), f"{name} still sends the Seer up a lift"


def test_seer_track_card_exists():
    track = [a for t, a in tags("cards.html") if "track" in a.get("class", "").split()]
    assert len(track) == 1, "one Seer track card"
    rungs = [a for t, a in tags("cards.html") if "rung" in a.get("class", "").split()]
    assert [a.get("data-floor") for a in rungs] == ["obscura", "scriptorium", "hall", "dungeon", "throne"], \
        "five rungs, top to bottom, and none on the Battlements"


def test_one_figure_per_space():
    """Two Ø32 bases cannot share one Ø33 socket."""
    text = _text("rulebook.html").lower()
    assert "can share a space" not in text
    assert "one figure" in text


def test_glossary_names_reach_and_stair_space():
    dts = re.findall(r"<dt[^>]*>(.*?)</dt>", read("rulebook.html"), re.S)
    names = [re.sub(r"<[^>]+>", "", d).strip() for d in dts]
    for term in ("Reach", "Stair space"):
        assert term in names, f"glossary defines {term}"
