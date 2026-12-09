# My Wonderland: Year of 2026 — Build Plan

Source: *1st Draft - Outline* (Basecamp › Sean's Wonderland › Visual Art Contest, Oct 17 2026).

Central question: **what if growing up isn't about finding the missing piece, but realizing we can design our own game?**

Everything below is a physical object that appears on camera. It is planned so the film can show
it being made (the CAD stages double as B-roll) and so the ending works: the board has to be
re-arrangeable and has to look unfinished on purpose.

---

## 1. The system (shared by every piece)

| Rule | Value | Why |
| --- | --- | --- |
| Piece base | Ø32 mm disc, 6 mm tall, chamfered top | Every piece reads as part of one set |
| Magnet pocket | Ø5.2 × 2.2 mm under every base | Pieces "click" onto the board, a satisfying sound on camera |
| Chapter number | Engraved on the base top (01–04) | Ties the object to the chapter on screen |
| Board socket | Ø32.6 mm × 3 mm recess | Any piece fits any socket, so the order can change (Ending) |
| Printer | FDM, PLA, 0.2 mm layers, 0.4 mm nozzle | Pieces stand up, no supports |
| Colour | One filament colour per chapter | Colour tells the story even with no narration |

## 2. What to build, in story order

| # | Object | Scene | Design idea | Colour |
| --- | --- | --- | --- | --- |
| 1 | **AI piece** | Opening + Ch 1 | A four-point "sparkle" (the icon AI wears in 2026) standing upright in the base like a trophy. Tallest piece on the board: *powerful, but how do I use it?* | Electric blue |
| 2 | **Literature piece** | Ch 2 | An open book whose pages curl up into a question mark. Slower, quieter shape: understanding vs. information | Warm paper white |
| 3 | **Experience piece** | Ch 3 | A camera lens / film reel (BIHZ Times). Hollow centre you can look *through* | Film-amber |
| 4 | **Me (player pawn)** | All chapters | Simple, faceless pawn, smaller than the AI piece | Neutral grey |
| 5 | **The board** | Ch 4 + Ending | 4 hex tiles (one per chapter) that lock together like puzzle pieces, plus a centre tile with an **empty socket** — the "missing piece". Tiles can be re-ordered | Natural / white |
| 6 | **The blank piece** | Ending | A plain base with nothing on it: the piece *you* design. Answers "the missing piece" | Clear / translucent |
| 7 | **Rule card stand** | Ch 4 + Ending | Holds a card that reads "RULES:" and is otherwise blank — then I start writing on it | Grey |
| 8 | **Choice die** (optional) | Ch 4 | A d6 with 5 engraved faces and one blank face | Black |
| 9 | **Box / title plate** (optional) | Opening titles | Lid with *My Wonderland: Year of 2026* in relief | Black |

Must-haves for a first cut of the film: 1, 2, 3, 4, 5, 6. Nice-to-haves: 7, 8, 9.

## 3. How each piece gets built (the "human process")

Each piece is built **in stages, one part at a time**, and every stage is saved as its own model and
picture in `renders/process/<piece>/`. These are the sketch-to-object frames for the film.

1. **Sketch** the 2D idea (the silhouette).
2. **Base** — the shared standard disc.
3. **Body** — the main form, alone.
4. **Join** body to base.
5. **Details** — chapter number, small features.
6. **Check** — printability check (FDM), fix what fails.
7. **Export** STL → slice → print (`/print3d`), then a photoreal render (`/render`).

Stress check (`/fea`) is only for the thin parts that get handled a lot: the board's puzzle tabs and
the card-stand slot.

## 4. Order of work

1. AI piece (it's the first thing pulled out of the printer) ✅ modelled, print-checked, STLs exported — see `renders/process/ai_piece/PROCESS.md`
2. Board tiles + centre "missing piece" tile (so every other piece has a home to test fit in)
3. Literature piece
4. Experience piece
5. Player pawn + blank piece
6. Rule card stand, die, box (if time)
7. Renders of every piece + a turntable of the full board for the title sequence
8. Print, photograph, film

## 5. Open questions for you

- Printer model? (needed for slicing and the build-volume check)
- Real size: is a Ø32 mm base right in your hands on camera, or bigger (40 mm) for close-ups?
- Should the chapter numbers be there, or should pieces stay wordless?
