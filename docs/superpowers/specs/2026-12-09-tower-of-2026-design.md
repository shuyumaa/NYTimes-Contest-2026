# The Tower of 2026 — Design

*A medieval-dungeon board game, 3D-printed, built to be filmed. The centrepiece of the short film
"My Wonderland: Year of 2026" (script: Basecamp › Sean's Wonderland › 1st Draft - Outline).*

## 1. Intent

The film asks: **what if growing up isn't about finding the missing piece, but realizing we can
design our own game?** The game is the film's metaphor made physical. Each floor of the tower is a
chapter of the year, and the ending shows the game being rebuilt by hand.

- Who it's for: the contest judges (on camera) first; people actually playing it second.
- Quality bar: miniature-game level, comparable in complexity and finish to commercial licensed
  miniature games (sculpted characters, 3D terrain, lighting), but 100% original.
- Medium: printed on a Bambu Lab P2S + AMS 2 Pro, sliced in Bambu Studio, filmed on a Sony A7 IV
  with the FE 24-70 f/2.8 GM II.

### Goals
- A tower with 4 rotating floors over a fixed dungeon cellar, each floor a lit, open-front diorama.
- A playable game: real rules, cards, tokens, a win condition that is deliberately left blank.
- 7 original sculpted characters whose bases and abilities tie into the board.
- Every visible surface survives a close-up: about 0.03 mm per pixel at the lens's closest focus.

### Non-goals
- Not a mass-produced product: no injection moulding, no packaging art.
- No electronics that need a custom PCB.
- No app or digital component.

### Anti-goals (a failure even if it works)
- Anything that resembles an existing game, show or character (names, silhouettes, logos).
- Layer lines, stringing or glossy glare visible in the hero shots.
- Floors that wobble, drift or don't return to the same spot between takes.
- Visible wires, battery boxes or screw heads on the camera side.

## 2. Approaches considered

| | Approach | Trade-off | Result |
| --- | --- | --- | --- |
| A | **Rotating tower**, 4 floors on a spindle over a fixed cellar | Most original and cinematic, and the ending is a restack. Hardest mechanically | **Chosen**, in a medieval dungeon style |
| B | Modular hex-tile map | Classic and easy to rearrange, but films mostly from above | Not chosen |
| C | Dungeon-in-a-box | Great opening reveal, hard to light inside, a lot of printing | Not chosen. The "a door you build yourself" idea moved into A's ending |

## 3. The board (physical)

Overall: about Ø220 mm × 450 mm tall. P2S limit: parts ≤ 246 × 246 × 250 mm.

| Level | Room | Chapter | Key props | Light |
| --- | --- | --- | --- | --- |
| Cellar (fixed) | **The Dungeon** | Opening | Portcullis, chains, torches, the Seer's throne, start spaces | Dim red + torch flicker |
| Floor 1 | **The Hall of Echoes** | Ch 1 | Scrying pool (translucent cyan), rune pillars | Cold cyan |
| Floor 2 | **The Scriptorium** | Ch 2 | Chained books, lectern, candles, ladder | Warm flicker |
| Floor 3 | **The Camera Obscura** | Ch 3 | Pinhole lens in the wall, projection screen, portraits, map table | Amber beam |
| Floor 4 | **The Unbuilt Battlements** | Ch 4 | Scaffolding, wooden crane, empty plinth with a socket | Cool moonlight |
| Roof | Removable cap | — | Lifts off for top-down shots | — |

### Structure (each floor)
- **Floor disc**: Ø220 mm, 8 printed spaces in a ring around the spindle, each space a Ø33 mm
  socket with a 6×3 mm magnet (pieces click in).
- **Back wall shell**: 270° of stone wall, open front (90°) facing the camera. Inner clear height
  ≥ 80 mm so the 24 mm lens can see inside.
- **Stair segment**: one per floor, at a fixed position on the disc. Climbing is possible only
  when your floor's stair lines up with the opening of the floor above.
- **Hub**: a 608 bearing pressed into a PETG hub, riding on a fixed Ø8 mm steel spindle. Floors
  rest on printed spacer collars, so each floor turns on its own.
- **Click positions**: 8 positions, 45° apart, made by magnet pairs (6×3 mm) in the hub and collar.
  They give repeatable positions for re-takes and stop-motion.
- **Battery bay**: a hidden pocket under each floor disc, reached from below, holding a switched
  CR2032 holder (2×AAA for Dungeon and Hall). Wires run in printed channels behind the walls.
- **Printing split** (per floor): disc, wall shell (2 halves if needed), stair, props. Each part
  sits on a flat face; walls print upright.

## 4. Gameplay

**Players:** 1–4, all playing together against the Seer (the board runs the Seer).
**Length:** 30–45 min.

### Setup
Heroes start in the Dungeon. The Seer sits on its throne. Each floor gets turned to a random
position. Shuffle three decks: Answers (Hall of Echoes), Pages (Scriptorium), Moments (Camera
Obscura).

### Your turn (in order)
1. **Turn**: rotate any one floor one click (45°). This is how you open and close paths.
2. **Move**: up to 2 spaces around your floor, or climb if your floor's stair lines up with the
   opening above.
3. **Room action**: the room you're in decides it:
   - **Hall of Echoes**: draw an **Answer** card. Answers are strong (move 3, skip a floor, cancel
     a Seer move), but each one drawn adds 1 **Static**.
   - **Scriptorium**: spend your action reading. Gain 1 **Insight**. Insight cancels Static 1:1 and
     lets you look at the next Seer card.
   - **Camera Obscura**: turn something that happened into a **Memory**. Discard any card or token
     to take a Memory tile (it records what you went through).
   - **Battlements**: place a Memory on the empty plinth.

### The Seer's turn (after each round)
Flip a **Seer card**. It may rotate a floor, move the Seer's reach up or down the Seer track, or
send Echo Wisps onto spaces. The Seer itself never leaves the throne: at ~140 mm it fits no floor,
and the tower has no lift (ruled 2026-12-13, see docs/characters.md). Its reach is a Static token
on the track. At **6 Static**, the reach jumps to your floor and that hero goes back to an empty
start space in the Dungeon.

### Ending (the twist)
The last page of the rulebook, **"How to Win"**, is blank. When all heroes reach the Battlements,
the players decide together what winning means, write it on the page, and play it out. The Blank
Piece is placed on the plinth. That's the missing piece: the players make it.

### Components to make
- Cards (printed on paper, ~63×88 mm): 18 Answers, 18 Pages, 18 Moments, 16 Seer cards.
- Tokens: 20 Static (printed discs), 15 Insight, 12 Memory tiles (with photo inlay slots, which
  hold real stills from the film's Chapter 3).
- Rulebook (folded booklet) with the blank last page.

## 5. Characters

All characters: base Ø32 mm (boss Ø60 mm) with a 5×2 mm magnet that clicks into the board's
sockets. Each has a "best side" that faces the camera. Original designs only.

| Character | Role | Scale | Look | Board tie-in |
| --- | --- | --- | --- | --- |
| **The Faceless Seer** | Boss (secretly AI) | ~140 mm | Hooded robe, blank mirror face, too many fingers, scrying orb, crown of floating runes with a hidden four-point star | Sits on the throne all game; its reach is tracked on the Seer track. Its orb and face light up |
| **The Apprentice** | Player (you) | ~45 mm | Young traveller, satchel, unfinished map scroll | Starting piece |
| **The Archivist** | Guardian of floor 2 | ~50 mm | Monk whose robe is made of pages, chained book | A Scriptorium action gives +1 Insight when here |
| **The Obscura Keeper** | Guardian of floor 3 | ~55 mm | Moth-winged keeper with a lens lantern (lit) | Memory tiles cost nothing when here |
| **The Echo Smith** | Guardian of floor 1 | ~50 mm | Masked rune-smith at the scrying pool, hammer of light | Answers add no Static when here |
| **Echo Wisps ×4** | Seer minions | ~25 mm | Small hooded flames | Block spaces |
| **The Blank Piece** | The missing piece | ~45 mm | Rough-cut stone pawn, no features | Placed in the ending |

## 6. Built for the camera (A7 IV + 24-70 GM II)

- At closest focus the frame is about 110 mm wide, about 0.03 mm per 4K pixel. So:
  - Hero characters and room props print with **0.08 mm layers** (0.2 mm nozzle for figures
    under 50 mm). Structure prints at 0.2 mm.
  - Visible plastic is **matte**; glossy PETG stays hidden.
  - Characters are painted (primer, speed paints, wash, drybrush). Stone is drybrushed.
- Every floor is open at the front, ≥ 80 mm inside. The roof lifts off.
- Depth layers in each room (foreground rail or column, character, background props) so f/2.8
  shots fall off nicely.
- Darks are charcoal with texture, never pure black.
- Click positions mean any shot can be repeated exactly.

## 7. Materials and parts

### Filament (Bambu)
| Material | Colour | Amount | Used for | Why |
| --- | --- | --- | --- | --- |
| **PLA Matte** | Charcoal | 2 kg | Dungeon, wall shells | Matte = no glare, sharp detail, easy to paint |
| PLA Matte | Ash Grey | 2 kg | Stone floors, stairs, plinth | |
| PLA Matte | Dark Brown | 1 kg | Wood: scaffolding, crane, shelves, doors | |
| PLA Matte | Ivory White | 1 kg | Characters (paint base), books, parchment | Takes paint well |
| **PLA Translucent** | Cyan | 0.5–1 kg | Scrying pool, runes | Glows over an LED |
| PLA Translucent | Clear | 0.5–1 kg | Seer's orb and mirror face, lantern glass, windows | |
| **PETG HF** | Black | 1 kg | Bearing hubs, spindle collars, battery bays | Tougher and holds a press fit; hidden from camera |
| PLA Support for PLA | — | 0.5 kg (optional) | Support interface under character overhangs | Cleaner undersides |

**Rule:** PLA Matte for everything the camera sees, PETG only for hidden parts that take load.
PLA is stiffer and sharper for detail, while PETG is tougher but shiny and strings.

### Printer extras
- 0.2 mm hotend for the P2S (character detail).
- Textured PEI plate (the default) and a smooth plate (for flat-bottomed tiles, cleaner bottoms).

### Mechanical
- Ø8 mm steel rod, 500 mm. 608 bearings ×5. 6×3 mm magnets ×40. 5×2 mm magnets ×50.
- M3 heat-set inserts + M3 screws kit. CA glue.

### Lighting (simple version: no PCB, no code)
- Pre-wired 3 V micro LEDs (0603) with resistors: warm white, cyan, red, cool white, ~20 each.
- Pre-wired flickering candle LEDs, 3 V, ~10.
- Switched CR2032 holders ×7, CR2032 ×20. Switched 2×AAA holders ×2.
- 30 AWG silicone wire, heat-shrink, soldering iron + solder.
- Optional upgrade (animated light): Seeed XIAO RP2040, WS2812B mini LEDs, 500 mAh LiPo + USB-C
  charger board.

### Paint
- Grey spray primer, Army Painter Speedpaint starter set, brown + black wash, drybrush, fine brushes.

### Filming kit
- Tripod, motorised turntable, 1–2 bi-colour LED panels + diffusion, black velvet backdrop, haze
  spray, remote shutter / Creators' App.
- Camera: 4K 24p 10-bit 4:2:2, 1/50, S-Cinetone (S-Log3 only if grading), 4K 60p for slow-mo,
  Breathing Compensation on, manual focus + peaking for macro, f/2.8 for single-character shots,
  f/5.6–8 for whole floors. Interval Shooting + the P2S camera for printing time-lapses.

## 8. Tools and process
- Hard-surface parts (floors, walls, hubs, stairs, sockets): **text-to-cad (build123d)**, with
  the FDM check run on every part and an FEA check on the hub, collar and stair.
- Organic parts (characters, roots, books, flames): **printkit (modeler skill)**, sculpted in
  Blender, with joints kept in CadQuery. Built component by component.
- Every part is built in stages (shape → fit → detail), and each stage is saved as a picture for
  the film's process B-roll.
- Photoreal renders (text-to-cad render) for the title sequence. Slicing is done in Bambu Studio
  by the user; files are delivered as 3MF per plate.

## 9. Left to the builder
- Exact prop layouts inside each room, within the camera rules above.
- Card text and art (the user may want to write card text; drafts are fine).
- Wall stone pattern and texture details.
- Exact LED counts per room (within the battery limits).

## 10. Calls made by Claude (check these)
- Players cooperate against the Seer instead of competing with each other: better fits the film's
  message.
- 8 click positions per floor (45°).
- Floor 1 gets a guardian of its own (The Echo Smith) so all three chapter floors match.
- One battery per floor instead of a slip ring, because the floors turn independently.
- Memory tiles hold real stills from the film: Chapter 3's photos become game pieces.
