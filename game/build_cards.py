"""Build game/cards.html (and cards.pdf) from game/card_text.md.

    python game/build_cards.py          # html only
    python game/build_cards.py --pdf    # html and pdf (Node + Playwright's Chromium)

Rewrite the text in card_text.md, run this again, print cards.pdf at 100 % on A4.
Each deck is a room of the painted tower; see game/DESIGN_NOTES.md for the plan behind it."""
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT = HERE / "card_text.md"

DECKS = {
    #  key       heading word  room                    count  back art
    "answer": ("Answer", "the Hall of Echoes", 18, "back-answer.png"),
    "page": ("Page", "the Scriptorium", 18, "back-page.png"),
    "moment": ("Moment", "the Camera Obscura", 18, "back-moment.png"),
    "seer": ("Seer", "the Dungeon", 16, "back-seer.png"),
}
BACK_NAME = {"answer": "Answers", "page": "Pages", "moment": "Moments", "seer": "The Seer"}
ORDINAL = ("first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth "
           "thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth").split()

# A4 holds 3 × 3 trimmed cards (189 × 264 mm). The bleed runs round the block, not round each card:
# 3 × (63 + 6) = 207 mm will not fit a home printer's printable width.
CARD_W, CARD_H, BLEED = 63, 88, 3


def parse():
    cards = []
    for block in re.split(r"^### ", TEXT.read_text(), flags=re.M)[1:]:
        head, *lines = block.strip().splitlines()
        m = re.match(r"(Answer|Page|Moment|Seer) (\d+): (.+)", head)
        if not m:
            raise SystemExit(f"card_text.md: cannot read the heading '{head}'")
        kind, n, title = m.groups()
        fields = dict(re.match(r"(\w+):\s*(.*)", l).groups() for l in lines if re.match(r"\w+:", l))
        deck = {"Answer": "answer", "Page": "page", "Moment": "moment", "Seer": "seer"}[kind]
        cards.append(dict(deck=deck, n=int(n), title=title, **fields))
    for deck, (_, _, count, _) in DECKS.items():
        got = sum(c["deck"] == deck for c in cards)
        if got != count:
            raise SystemExit(f"card_text.md: {got} {deck} cards, the game needs {count}")
    return cards


def e(s):
    return html.escape(s, quote=True)


def art(card):
    a = card.get("art", "").strip()
    if card["deck"] == "moment":
        return ('<div class="slot photo" data-for="Sean\'s still">'
                '<p>Your still goes here</p><p class="small">a 3:2 print, 55 × 37 mm</p></div>')
    if a.startswith("slot:"):
        who = a.split(":", 1)[1].strip()
        return (f'<div class="slot" data-for="{e(who)}">'
                f'<p>The {e(who)}</p><p class="small">your own art goes here</p></div>')
    return f'<div class="window"><img src="art/{e(a)}.png" alt=""></div>'


def face(c):
    word, room, count, _ = DECKS[c["deck"]]
    t, eff, note = e(c["title"]), e(c.get("effect", "")), e(c.get("note", ""))
    head = f'<section class="card {c["deck"]}" data-deck="{c["deck"]}" data-side="face">'
    if c["deck"] == "answer":
        body = (f'{art(c)}<h2>{t}</h2><p class="effect">{eff}</p><p class="note">{note}</p>'
                f'<p class="foot"><span>adds 1 Static</span><span>Answer {c["n"]} of {count}</span></p>')
    elif c["deck"] == "page":
        body = (f'<header><h2>{t}</h2>{art(c)}</header>'
                f'<p class="effect">{eff}</p><p class="note">{note}</p>'
                f'<p class="foot">the {ORDINAL[c["n"] - 1]} leaf</p>')
    elif c["deck"] == "moment":
        body = (f'<p class="edge">Frame {c["n"]:02d}</p>{art(c)}<h2>{t}</h2>'
                f'<p class="note">{note}</p><p class="effect">{eff}</p>'
                f'<p class="foot">Moment {c["n"]} of {count}</p>')
    else:
        body = (f'{art(c)}<h2>{t}</h2><p class="order">{eff}</p><p class="note">{note}</p>'
                f'<p class="foot">Seer {c["n"]} of {count}</p>')
    return head + body + "</section>"


def back(deck):
    word, room, _, img = DECKS[deck]
    return (f'<section class="card back {deck}" data-deck="{deck}" data-side="back">'
            f'<img src="art/{img}" alt=""><div class="plate"><h2>{BACK_NAME[deck]}</h2>'
            f'<p>from {room}</p></div></section>')


def marks():
    """Crop marks in the margin, on each trim line: 4 verticals × top/bottom, 4 horizontals × left/right."""
    out = []
    x0, y0 = (210 - 3 * CARD_W) / 2, (297 - 3 * CARD_H) / 2
    for i in range(4):
        x, y = x0 + i * CARD_W, y0 + i * CARD_H
        out += [f'<i class="mark v" style="left:{x:.2f}mm;top:{y0 - BLEED - 8:.2f}mm"></i>',
                f'<i class="mark v" style="left:{x:.2f}mm;top:{y0 + 3 * CARD_H + BLEED + 2:.2f}mm"></i>',
                f'<i class="mark h" style="top:{y:.2f}mm;left:{x0 - BLEED - 8:.2f}mm"></i>',
                f'<i class="mark h" style="top:{y:.2f}mm;left:{x0 + 3 * CARD_W + BLEED + 2:.2f}mm"></i>']
    return "".join(out)


# The Seer track: the whole tower stacked, so the reach token sits on the floor it watches. A Static
# token is Ø20, too big for five rungs on one card, so the track is a strip two cards tall on its own
# page, where no crop line crosses it. Rung heights are where each floor sits in track-tower.png.
TRACK_W, TRACK_H = 63, 176
RUNGS = [("obscura", "the Obscura", 35.7), ("scriptorium", "the Scriptorium", 54.9),
         ("hall", "the Hall of Echoes", 75.5), ("dungeon", "the Dungeon", 91.2)]


def track():
    rungs = "".join(f'<div class="rung{" left" if i % 2 else ""}" data-floor="{k}" style="top:{y}%"><i></i><span>{e(name)}</span></div>'
                    for i, (k, name, y) in enumerate(RUNGS))     # zigzag: the Dungeon is too shallow to stack rings
    return ('<section class="card seer track" data-deck="seer" data-side="track">'
            "<h2>The Seer\u2019s reach</h2>"
            '<p class="how">Its Static token sits on the floor it watches. Heroes there, or lower, take 1 Static after each Seer card.</p>'
            f'<div class="tower"><img src="art/track-tower.png" alt="">'
            '<p class="beyond" style="top:14.7%">out of its reach</p>'
            f'{rungs}</div>'
            '<div class="rung base" data-floor="throne"><i></i><span>the throne, where it starts</span></div>'
            '<p class="rule">Seer cards move it one floor at a time. When a hero reaches 6 Static, it jumps to that hero\u2019s floor.</p>'
            '<p class="foot">The Seer track</p></section>')


def track_sheet():
    x0, y0, b = (210 - TRACK_W) / 2, (297 - TRACK_H) / 2, BLEED
    m = []
    for x in (x0, x0 + TRACK_W):
        m += [f'<i class="mark v" style="left:{x:.2f}mm;top:{y0 - b - 8:.2f}mm"></i>',
              f'<i class="mark v" style="left:{x:.2f}mm;top:{y0 + TRACK_H + b + 2:.2f}mm"></i>']
    for y in (y0, y0 + TRACK_H):
        m += [f'<i class="mark h" style="top:{y:.2f}mm;left:{x0 - b - 8:.2f}mm"></i>',
              f'<i class="mark h" style="top:{y:.2f}mm;left:{x0 + TRACK_W + b + 2:.2f}mm"></i>']
    return f'<div class="sheet seer trackpage">{"".join(m)}<div class="block">{track()}</div></div>'


def sheets(cards):
    out = []
    for deck in DECKS:
        faces = [face(c) for c in cards if c["deck"] == deck]
        for i in range(0, len(faces), 9):
            out.append(f'<div class="sheet {deck}">{marks()}<div class="block">{"".join(faces[i:i + 9])}</div></div>')
        n = min(9, len(faces))
        # backs: same grid; print duplex, flip on the long edge
        out.append(f'<div class="sheet {deck} backs">{marks()}<div class="block">{"".join(back(deck) for _ in range(n))}</div></div>')
    out.append(track_sheet())
    return "".join(out)


CSS = (HERE / "cards.css").read_text()


def build():
    cards = parse()
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>The Tower of 2026: cards</title>
<style>{CSS}</style></head>
<body>{sheets(cards)}</body></html>
"""
    (HERE / "cards.html").write_text(page)
    print(f"cards.html: {len(cards)} faces, {len(DECKS)} backs")


def pdf():
    """Chromium prints the PDFs: Playwright's Node package (installed globally here)."""
    import os
    import subprocess
    env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
    subprocess.run(["node", str(HERE / "print_pdf.js")], check=True, env=env)


if __name__ == "__main__":
    build()
    if "--pdf" in sys.argv:
        pdf()
