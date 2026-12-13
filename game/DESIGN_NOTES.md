# Game components: design notes

The cards, tokens and rulebook for the Tower of 2026. These notes record the plan written before
anything was built, its review against the "AI defaults" list, and the critique of every screenshot.

Product context is inferred from the brief, because Sean asked for no check-ins. The assumptions are
marked. The cards are printed at home on A4, cut out, and handled at a table and on camera (A7 IV,
24-70 GM II). Players are Sean and friends, 1–4, cooperative. The cards must read at arm's length
and in a close-up.

## 1. Token plan (written before building)

### Colour: each deck is one painted room

The palette is sampled from the painted tower: the `STONE` palettes in `renders/scenes/scene.py`
and the pigments in `docs/painting.md`. Each deck takes the room it is drawn in, so a card's colour
tells you where it came from before you read a word.

| Deck | Room, chapter | Ground | Ink | Accent | Source |
| --- | --- | --- | --- | --- | --- |
| Answers | Hall of Echoes, ch. 1 (AI) | pewter `#5b615c` | pewter edge `#dfe2dc` | celadon pool `#9dbcab` | hall stone base / edge; celadon |
| Pages | Scriptorium, ch. 2 (literature) | vellum `#e6dcc4` | iron-gall `#2b2118` | weld `#a8832a` | scriptorium edge; oak-gall black; weld yellow |
| Moments | Camera Obscura, ch. 3 (photo/film) | mulberry `#4e3440` | bone `#e9e0cc` | safelight `#8a3a32` | obscura base; linen; the dusk safelight lamp |
| Seer | Dungeon, the opening | soot `#2b2925` | tallow `#d8c9a3` | verdigris `#5d7a68` | dungeon wash/base; tallow; the damp stain |
| Rulebook | Battlements, ch. 4 | limestone `#d9d3c4` | umber `#2f2a20` | each chapter's accent | battlements edge, greyed |

- There are no gradients. Shading comes from the renders, not from CSS washes.
- Darks are charcoal or pigment, never `#000` or a tinted `#111`.

### Type: the Fell types

- **IM Fell Great Primer** (roman and italic) for titles and the rulebook's headings.
- **IM Fell English** (roman and italic) for rules text and flavour.

Both are Igino Marini's digitisations of the types Bishop John Fell gave the Oxford press in the
1670s, under the SIL Open Font License (the licence is in `game/fonts/OFL.txt`).

- **Why these:** they're printing types, not costume blackletter. Their slightly rough, inked edges
  were scanned from real impressions, so they carry a made-by-hand texture without a fake
  "distressed" filter. And they belong to the Scriptorium's chapter: reading and writing.
- **One family, two sizes of type:**
  - card title 12.5 pt, Great Primer
  - rules 8.4 pt on 10.6 pt, Fell English
  - flavour 7.8 pt, italic
  - card foot 6.6 pt
  - rulebook body 10.5 pt on 14.5 pt; headings 21 pt and 14 pt
- **No all-caps anywhere.** Emphasis is italic or size. The figures are Fell's old-style figures.

### Layout: four card structures, not one card in four colours

Cards are 63 × 88 mm with a 3 mm bleed, printed 3 × 3 on A4 with crop marks. The corners are
square, cut with a craft knife, and nothing is rounded. Each deck's structure follows what its
room does:

```
Answers (a window onto the pool)    Pages (a manuscript leaf)
┌───────────────────────┐           ┌───────────────────────┐
│┌─────────────────────┐│           │ Title           ▢ art │
││  hall render crop   ││           │ ───────────────────── │
││  (celadon inset rule)│           │ Drop-cap rules text   │
│└─────────────────────┘│           │ on ruled baselines…   │
│ Title                 │           │                       │
│ Effect text           │           │ italic margin note    │
│                       │           │                       │
│ +1 Static        7/18 │           │ Pages · leaf 7        │
└───────────────────────┘           └───────────────────────┘

Moments (a contact-sheet frame)     Seer (an order nailed to a door)
┌───────────────────────┐           ┌───────────────────────┐
│▮ ▮ ▮ ▮ ▮ ▮ ▮ ▮ ▮ ▮ ▮ ▮│           │ ┌───────────────────┐ │
│┌─────────────────────┐│           │ │ empty slot: the   │ │
││ your photo goes here││           │ │ Seer, Sean's art  │ │
││   (framed slot)     ││           │ └───────────────────┘ │
│└─────────────────────┘│           │                       │
│ Title, caption italic │           │   One large order.    │
│ Frame 07              │           │                       │
└───────────────────────┘           └───────────────────────┘
```

- **Alignment:** left-aligned rag everywhere except the Seer's single order, which is centred,
  because it is the only card read aloud like a proclamation.
- **Art:** only crops of our own renders, from `renders/scenes/*.png`. Each one is listed in
  `game/art/SOURCES.md`.
- **Character art:** where a card needs a character (the Seer, the Wisps, a guardian), it gets a
  framed empty slot labelled with whose art goes there. Sean draws, photographs or renders his own.
- **Moments:** these hold Sean's own film stills, so every Moment has an empty photo slot.
- **Backs:** one per deck, a full-bleed crop of that room's render with the deck's name in Great
  Primer.

### Principles
1. A card's room is legible from across the table: by colour first, structure second, words third.
2. The renders are the only pictures. CSS draws borders and rules, never ornaments or icons.
3. Nothing pretends to be old. No parchment textures, torn edges or fake stains: the paint on the
   real tower is the patina.
4. Text is a draft for Sean to rewrite (`game/card_text.md`, every card marked "DRAFT — edit me").

## 2. Review of the plan against the AI defaults

| Default | Risk here | Decision |
| --- | --- | --- |
| Cream ground + terracotta accent | The vellum Pages deck is cream. | Its accent is weld yellow and iron-gall black, no clay red. The rulebook is a cooler, greyed limestone. **Revised:** I first had madder red as the Pages accent. Madder on vellum reads as the cream + terracotta default, so it was cut. |
| Near-black + acid-green accent | The Seer deck is dark. | The accent is verdigris, a dull grey-green from the dungeon's damp stain, at low chroma. Its ground is warm soot, not `#111`. |
| Broadsheet hairlines, zero radius, dense columns | Square corners and rules. | Square corners are real (knife-cut card). Rules are used only on Answers (one inset rule) and Pages (baselines). There are no multi-column grids. |
| Identical rounded cards, one radius, grey shadow, gradient washes | A card set *is* repeated cards. | Four structurally different decks. No radius, no box-shadow and no gradients. |
| All-caps eyebrow labels, middle-dot meta, "WORD — fragment", mono labels, → arrows | Card footers tempt "ANSWER · 7/18". | The footer is set in italic lowercase, "Answer, 7 of 18". No eyebrows, no mono, no arrows. **Revised:** the Pages sketch footer "Pages · leaf 7" became "the seventh leaf". |
| Big number + small label hero | The Static cost. | It's written as words in the effect line, not a big numeral badge. |
| Accent on a single word in a title | Tempting for "Static". | Not done. Glossary terms are capitalised in the text, which is enough. |

**Revisions made:** Pages accent madder → weld; Pages footer rewritten; the Answer cost moved
from a corner numeral badge into the effect line. Rulebook ground greyed from `#e6dccb` to
`#d9d3c4` to step further from cream.

## 3. Critique of the screenshots

Every card face, every back and all eight rulebook pages were screenshotted at print size (Playwright, A4 sheets at 2x) and read against two lists: impeccable's craft floor and frontend-design's AI defaults. Three passes were made. Each finding is listed with what was done.

### Pass 1: the first build

| Where | Finding | Fix |
|---|---|---|
| Pages, face | The drop cap floated two lines deep, but most effects are one or two lines, so the cap hung below the text and broke the left edge. | The first letter is now a raised initial in weld (17 pt, on the baseline). It works on a one-line effect. |
| Seer, back | The heading was italic and the colour was inherited from the face, so it read as a caption, not a deck name. | Roman type at 19 pt, in tallow on soot, like the other three backs. |
| All faces | The lower third was empty on short cards; it looked like a template waiting for content. | Effect text went up a size (9 pt on 11.4 pt), and the flavour note moved to the foot of the card. |
| Pages, face | A coloured side rule ran beside the note: the "accent bar" tell. | Removed. The note now begins with a weld pilcrow, as a scribe marks a gloss. |
| Rulebook | Body text was 10 pt on an A5 page that a 13-year-old reads at arm's length, and the steps were set in fake bold. | Body 11.5 pt on 16 pt, h2 24 pt, h3 15 pt. Steps use Fell Great Primer, a real heavier cut, not synthetic bold. |
| Rulebook | Round bullets came from the browser default. | En-dash markers in umber. |
| Rulebook | Contrast: the celadon room heading and the cover folio fell below 4.5:1 on limestone. | Celadon darkened to #557465, the lime-dark text to #574f3e, the cover folio to #a89d85. |

### Pass 2

| Where | Finding | Fix |
|---|---|---|
| Pages, face | A "2." widow: the last line of an effect was just the number. | `text-wrap: pretty` on effects and notes. |
| Pages, face | The leaf was empty below a short effect; the note floated in the middle. | The note sits at the foot of the leaf above a hairline, like a gloss at the bottom of a manuscript page. The ruled baselines run behind the effect only. |

### Pass 3, after the final renders

| Where | Finding | Fix |
|---|---|---|
| Answers art, back | The crops came from the old hall render, where the pool read as a white blob. | Re-cropped from the relit hall final (pool emission 0.35, the lamp hidden from the camera). |
| All art | The crops have to come from the current renders, not from stale files. | `game/art/make_art.py` was re-run after the six finals. `SOURCES.md` lists every crop and its render. |

### Pass 4, the fit fixes and the Seer track

The tower has no lift, and the 140 mm Seer fits no 85 mm floor (measured, `tests/check_figure_fit.py`).
So the Seer stays on the throne and what climbs is its reach.

| Where | Finding | Fix |
|---|---|---|
| Rules, Seer cards | Cards moved "the Seer up its lift", which doesn't exist. | The reach climbs and drops one floor; a Static token on the new Seer track marks it. |
| Seer track (new) | It needs to show five places in order, on a strip with the cards. | A 63 × 176 mm strip in the Seer deck's soot and tallow, the hero render's tower cropped up its length. A dashed Ø21 ring for the token sits beside each floor, zigzagging left and right so the Dungeon and Hall rings never touch. The throne is the foot, where the reach starts. "Out of its reach" marks the Battlements. |
| Rules, spaces | Two Ø32 bases can't share a Ø33 socket. | "Only one figure stands on a space." Cards say "empty space", not "socket". Wisps never go in the Dungeon (the start spaces are there). |
| Answers art | The hall crops were tuned to the old hall framing. | Re-centred on the new final: the pool ripples, the stair, the slate and the column. |
| Contrast | Weld room heading 3.3:1 and pewter 4.3:1 on limestone; celadon note 3.1:1 on pewter; the Seer foot 3.9:1 on soot. | Weld #6e5416 (4.8:1), pewter #545a55 (4.7:1), note #cfe0d5 (4.6:1), Seer foot #a39a85 (5.2:1). |
| Leading | Card effects at 1.27 and notes at 1.24. | 1.31 for both. |
| Rulebook folio | 8 pt, below the detector's floor. | 9 pt. It still sits as a quiet running foot. |

### Left standing, on purpose

- **Card type at 6.6 to 9 pt.** The detector reads the cards as a screen and asks for 12 px (9 pt) body text. A 63 × 88 mm card is read in the hand at 30 cm, where 7 to 9 pt is what printed cards use. The foot (6.6 pt) is the smallest; nothing is smaller. The Seer's order and card titles keep their tight display leading (1.08 to 1.18): they are one or two lines of 12.5 to 13.5 pt.
- **No border-radius anywhere but one.** Cards are die-cut square in the print shop's default. A rounded card on screen would be a lie about the object. The one circle is the token ring on the Seer track: it outlines a real round Static token.
- **Identical crop marks and a 3 mm bleed on every block.** These are print furniture, not design.
- **Character art slots are empty frames,** dashed in each deck's ink. They name who goes there, in Fell italic. Sean draws those figures.
