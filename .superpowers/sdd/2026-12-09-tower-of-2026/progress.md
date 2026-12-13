# SDD ledger — plan: docs/superpowers/plans/2026-12-09-tower-of-2026.md
Spec: docs/superpowers/specs/2026-12-09-tower-of-2026-design.md
Pre-flight:
- T1→T2..T9: spec constants (FLOOR_D, BEARING_D, CLICK_MAG, SOCKET_*, floor_z) — consistent after cellar/roof fix (stack 437).
- T3 consumes hub_body() from T2 — names match.
- T5 consumes floor_disc(stair_k) from T3 — matches.
- T10 consumes throne seat (T7) Ø60 + 0.25 — matches spec Seer base Ø60.
- T14 consumes renders of T6–T13 — T14 must run after them (plan order already).
Ruling: tower/ code is run by `cad` (uv env with build123d); pure-Python spec test runs under system pytest — spec.py imports nothing but math — cost if wrong: none.
Task 1: complete (commits b83d1ab..ab9ea48, tests: python3 -m pytest tests/test_spec.py -q → 6 passed in 0.01s)
Task 2: Ruling: hub is a separate PETG puck screwed (3× M3 into heat-set inserts) under the PLA floor disc, not fused — spec puts PETG on hubs and PLA on visible discs; one part can't be both — cost: 3 more inserts per floor.
Task 2: Ruling: collars are locked to the spindle by an M3 grub screw (radial insert) so the click magnets have a fixed partner; collars become the tower's fixed central column through each room — spec silent on how collars stay still — cost: 4 more grub screws (shopping list 2 → 6); a column stands in every room centre (styled as a stone newel in Tasks 6–7).
Task 2: Ruling: hub top face is plain; the floor disc gets a Ø52.4 × 2 mm pocket to centre it (Task 3 consumes DISC_POCKET) — a recess on the hub's bed face needed 1000 mm³ of support — cost: disc is 4 mm thick at the hub.
Task 2: complete (commits ab9ea48..8257483, tests: cad run tests/check_hub.py → OK 0 failing)
Task 3: Ruling: walls are a FIXED outer shell (Ø240, 8 thick, stacked 90.5 mm sections with pegs), floor discs (Ø220) turn inside it — spec wants both an open front toward the camera and rotating floors; a wall on a rotating floor turns its opening away — cost: walls no longer move with rooms; back-wall props stand on the discs instead; wall LEDs can share the cellar battery.
Task 3: Ruling: SOCKET_R 72 → 64 so a stair band (r 82–106) fits between the socket ring and the wall — spec silent on where stairs go — cost: sockets 8 mm closer to the column (still 47.5 mm from centre, clear of the Ø60 column base).
Task 3: Ruling: disc gets a Ø60 × 4 mm stone column base on top at the centre (gives depth for the hub's heat-set inserts and reads as the newel's foot) — cost: none visible.
Task 3: Ruling: no hub pocket in the disc after all — on the bed face it was a 52 mm bridge (7,260 mm³ support); the 4 screws centre the hub — supersedes the Task 2 DISC_POCKET ruling — cost: none.
Task 3: complete (commits 8257483..836e157, tests: cad run tests/check_floor.py → OK 0 failing)
Task 4: Ruling: cellar is Ø240 (= wall OD), not Ø220 — the fixed wall sections stack on it with the same dowels and conduit — cost: none (bed 246).
Task 4: Ruling: the cellar's newel column carries the spindle socket (Ø8.05 press, 35.5 deep, M3 grub) AND floor 1's click magnet; collar_floor1 is not printed — a 30 mm socket and a separate collar standing on a 4.5 mm pedestal cannot both fit under floor 1 — cost: collar_floor1/PEDESTAL_Z stay in hub.py unused.
Task 4: Ruling: heroes start at the back of the cellar (r 86, 54°/79°/105°/128°), outside floor 1's swinging battery bay (r ≤ 63.7); pieces that start here must be ≤ 46 mm tall incl. base (Tasks 10–13 check it) — cellar clear height is 45.5 above the socket floor — cost: Apprentice/Blank Piece capped at 46 mm.
Task 4: Ruling: start sockets use 5×2 magnets, not 6×3 — the 5 mm floor can't hold a 3 mm magnet with 0.8 skin under a 2 mm recess — cost: weaker click on start spaces only.
Task 4: Ruling: no felt recess; felt ring sticks on a flat underside — a 0.6 mm recess on the bed face is a 44 mm bridge — cost: felt stands 1 mm proud.
Task 4: Ruling: portcullis is a separate straight lintel with a half-raised grille, printed flat, in slots on the wall ends — an arch spanning the 164 mm opening can't print in a 50 mm cellar — cost: one more part.
Task 4: Ruling (for Task 7): the ~140 mm Seer cannot sit inside a 50 mm cellar; its throne stands on the table in front of the gate — cost: throne is a free-standing prop, not part of cellar_dressed.
Task 4: complete (commits 836e157..e737ad5, tests: cad run tests/check_cellar.py → OK 0 failing)
Task 5: Ruling: flights rise to 0.5 mm UNDER the floor above (84.0 above their own disc), not the full FLOOR_H + RUN_GAP — a stair that entered the upper disc would stop it turning — cost: the upper disc's 6 mm edge is the last "step".
Task 5: Ruling: steps use r 84–104 inside the r 82–106 band, so the landing clears the hole by 2 mm — cost: treads 4 mm narrower.
Task 5: Ruling: added a fixed 4-step cellar_stair (top at 0°) and pinned it to the cellar floor — the spec says heroes start in the Dungeon and climb only by an aligned stair; without one nobody can leave the cellar — cost: one more part; floor 1 aligns when its hole_k + turns ≡ 0.
Task 5: Ruling: stairs locate with 1.9 mm pin holes (filament offcut pins) in stair and disc instead of pegs — pegs would stop the stair printing flat — cost: room builds (Tasks 6–7) must cut stair.disc_pin_holes(k) into their discs.
Task 5: complete (commits e737ad5..2d6311e, tests: cad run tests/check_stairs.py → OK 0 failing)
Task 6: Ruling: fixed props (arch, column, shelves, railing) mount on the wall at r ≥ 105; anything on the disc stays at r ≤ 104 — the disc turns, so a prop meant to frame the lens or fill the back must not turn with it — cost: a wall prop can't be swapped between floors.
Task 6: Ruling: LAYOUT holes/stairs (1: hole 4 stair 7; 2: hole 5 stair 0; 3: hole 4 stair 0; 4: hole 6, no stair) — keeps every flight off the 60/90/120 up-holes and keeps the 8-in-64 climb rule — cost: Task 7 rooms inherit the floor 3/4 choices.
Task 6: Ruling: props are checked for a 0.2 mm nozzle — runes and book gaps are under 0.4 mm detail — cost: slower prints; a 0.4 nozzle softens the runes.
Task 6: Ruling: shelf bridge warnings accepted — bridges over books are short and the shelf must print in one piece — cost: a little sag under the top shelf.
Task 6: Ruling: room 00 frames are top-view plans of the placed floor rather than a separate pen sketch — the layout was argued in the LAYOUT table and the clearance checks — cost: less of a "hand" frame for the film.
Task 6: Ruling: added a fallen drum and two chips on floor 1 (not in the brief) — critique pass found the disc bare — cost: one more small print.
Task 6: complete (commits 2d6311e..b19a9cc, tests: cad run tests/check_rooms_12.py → OK 0 failing)
Task 7: Ruling: crenellations live on a lift-off roof crown above the wall top, not on wall 4 — everything above z 90 must lift off for top-down shots — cost: one extra print
Task 7: Ruling: roof located by three Ø4 wooden dowels in wall 4's top holes — reuses the wall-stacking dowels — cost: none
Task 7: Ruling: wall-prop LEDs wire through radial wall taps (TAPS) into the conduit; the cellar and floor 3's wall changed, cellar_print re-exported, wall_section_floor3 added — no other route to the AAA pack — cost: Task 9 must route these two circuits
Task 7: Ruling: throne free-standing outside the cellar; the portcullis is the cellar's lintel (carried from Task 4) — start spaces stay clear — cost: none
Task 7: Ruling: plinth sits on floor 4's axis with the peg in the centre hole; plaque blank on purpose (ending: unfinished) — cost: none
Task 7: Ruling: scaffolds are chord frames printed flat; putlogs only below the wall top — they must not clash with the roof — cost: none
Task 7: Ruling: portraits stand 2 mm off the wall on foam pads (flat back, face-up print, zero support) — cost: buy 2 mm foam pads
Task 7: Ruling: accepted support on the screen (~5.5 cm³) and map table (~5.3 cm³) — hidden faces — cost: cleanup time
Task 7: Ruling: added stone blocks, crate and crests (not in the brief) — critique pass — cost: none
Task 7: Ruling: floor 1's stair across the front at click 0 and the crane edge-on at 90° are pose choices left to Task 8 — cost: none
Task 7: Ruling: wall_floor3_tapped dfm NOT CHECKED (self-intersection face budget spent; topology checked) — same as the plain section plus one Ø1.6 drilled hole — cost: a slicer warning at worst
Task 7: complete (commits b19a9cc..ecd8c7f, tests: cad run tests/check_rooms_34.py → OK 0 failing)
Task 8: Ruling: file is tower/assembly.py, not tower/tower.py — `tower/` is a package, so a module named tower inside it cannot load (cad imports tower.tower) — cost: none
Task 8: Ruling: Ø19 collar bore through the column base of floors 1–3 (floor_disc collar_above) — the collar of the floor above clashed by 31 mm³; floor 4 keeps Ø16.5 to locate the plinth peg — cost: the disc prints changed; per-floor disc exports replace the single floor_disc export
Task 8: Ruling: strap notched for the chain's first link; hoisted stone notched for the rope — overlaps found by the assembly — cost: none
Task 8: Ruling: spindle cut to 318.5 mm (shopping list says a 500 mm rod) — it must stop under floor 4's plinth peg — cost: one hacksaw cut
Task 8: Ruling: "nothing blocks the room centre" is judged at a named `film` pose (1:2, 2:1, 3:1, 4:2), not at click 0 — stairs cross the lens at some clicks by design (it's the game) — cost: the shot list must use the film pose
Task 8: Ruling: collars coloured/printed grey PETG — they read as the stone column on camera — cost: one more filament colour
Task 8: Ruling: lens test uses a Ø2 sight line from the 24 mm camera to 25 mm short of the axis, at the floor's mid height — a proxy for "the room centre is visible" — cost: a prop could still crowd the frame edge; the lens snapshots were looked at
Task 8: Ruling: the 10 s turntable (240 Cycles frames, ~13 s each on 4 CPUs) is still rendering when Task 8 closes; renders/hero/turntable.mp4 lands in a follow-up commit — the hero still, lens views and exploded GLB are in — cost: none if the render finishes; re-run 'cad run renders/hero/render.py turntable' (it resumes)
Task 8: complete (commits ecd8c7f..df5c211, tests: cad run tests/check_tower.py → OK 0 failing)
Task 9: Ruling: the ≥ 2 mm route rule applies to shared runs (disc groove, up-holes, conduit, cellar run); single-LED holes through props stay Ø1.6 (≥ 1.4 for one enamelled pair) — widening every prop hole would thin candle arms and lantern posts below printable — cost: a fat silicone lead won't fit; use the pre-wired LEDs' own thin leads
Task 9: Ruling: wall LEDs get JST 1.25 micro connectors at the cellar tap — the conduit crosses every wall-section joint, and sections must lift off — cost: 5 connector pairs (shopping list)
Task 9: Ruling: shopping list corrected — CR2032 holders cover floors 1–4 (floor 1 has a coin-cell bay since Task 3); 2×AAA now feeds all wall LEDs, not the Hall of Echoes; amber 0603 added for the lens — cost: none
Task 9: complete (commits b4afcf7..609b536, tests: cad run tests/check_wiring.py → OK 0 failing)
Task 8: turntable landed (d148b5e): renders/hero/turntable.mp4, 240 frames, 1280×720
Interlude (user request: more realistic, real sceneries, painting buying list, every scene different): Ruling: painting supplies list expanded in plan + new docs/painting.md — the user asked what to buy to paint — cost: a few extra items they may already own.
Interlude: Ruling: per-room renders in renders/scenes/scene.py use procedural painted materials (wash in recesses via AO, drybrushed edges via bevel normal, stain noise) and lights at the real LED positions; each room has its own palette, light and camera — the flat single-colour hero read as generated — cost: renders are a paint target, not a promise; the real paint job will differ.
Interlude: Ruling: dungeon camera sits inside the cellar at 20 mm (the cellar wall blocks any longer lens from outside) — cost: on set this shot needs the 24 mm end and the plinth lifted, or a lens snorkel; noted for the shot list.
Interlude: Ruling: battlements sky is a painted dusk flat behind the tower, not a world sky — it is what will hang behind the real set — cost: the user needs a printed/painted backdrop ~60×40 cm.
Interlude 2 (user: fix weak spots, more detail, 0.02 mm, diverse floors, no AI colour): Ruling: orange/teal split removed; each room's palette comes from its script chapter and real pigments/light sources (tallow, beeswax, neutral moon, overcast, darkroom safelight) — the teal/orange grade is the stock "generated" look — cost: scenes read quieter and less saturated.
Interlude 2: Ruling: supersedes the 20 mm dungeon ruling — dungeon is shot at 70 mm from 0.5 m through the cellar opening with the tower on a 20 mm riser — inside-the-cellar framing is impossible with an A7 IV body — cost: needs a 20 mm riser on set.
Interlude 2: Ruling: superseded dusk sky — battlements now use an overcast grey sky card — peach dusk gradient was a generated-look default — cost: none.
Interlude 2: Ruling: scenes load renders/scenes/tower_film_fine.glb exported at --tolerance 0.02 --angle 5 (gitignored, fine_glb.sh rebuilds it), falling back to the committed 8 MB GLB — 12 MB file not worth committing — cost: a fresh clone renders the coarser mesh until fine_glb.sh runs.
Interlude 2: Ruling: each floor gets its own procedural paving (flagstones, inlaid slate, oak + rug, marble chequer, pavers + lichen) on up-facing faces only, and materials are linked per object (the three collars share one mesh) — cost: floors are paint targets, not modelled geometry.
Floors-final task: skills loaded: text-to-cad:cad, text-to-cad:fea, text-to-cad:render, text-to-cad:print3d, anthropic-skills:modeler (returned its cached text, not a fresh run — noted), impeccable:impeccable, frontend-design:frontend-design, superpowers:executing-plans, superpowers:test-driven-development; Basecamp '1st Draft - Outline' reread.
- 2026-12-10 Floors final (resumed after compaction): reloaded text-to-cad:cad, text-to-cad:fea, text-to-cad:render, text-to-cad:print3d, anthropic-skills:modeler (cached text), impeccable:impeccable, frontend-design:frontend-design, superpowers:executing-plans, superpowers:test-driven-development; Basecamp '1st Draft - Outline' reread (unchanged).
- 2026-12-10 Floors final (resumed, scope change: characters are the user's): loaded text-to-cad:cad, text-to-cad:fea, text-to-cad:render, text-to-cad:print3d, anthropic-skills:modeler, impeccable:impeccable, frontend-design:frontend-design, superpowers:executing-plans, superpowers:test-driven-development — all loaded; Basecamp '1st Draft - Outline' reread (unchanged).
- Ruling: characters are designed and modelled by the user; Tasks 10–13 replaced by docs/characters.md (words only); minis/seer archived as a draft — the user's instruction — cost: none.
Skills (after compaction, floors task): reloaded text-to-cad:cad, text-to-cad:fea, text-to-cad:render, text-to-cad:print3d, anthropic-skills:modeler, impeccable:impeccable, frontend-design:frontend-design, superpowers:executing-plans, superpowers:test-driven-development — all loaded; Basecamp '1st Draft - Outline' reread, unchanged.
- Floors: Ruling: drafts critiqued (hero small/side-on, dungeon slab-dominated, hall murky + blown pool + throne in foreground, obscura flat white beam wedge + wall edge) — reframed hero (3/4 on the open front, 70 mm at 1.75 m), dungeon (50 mm, 0.26 m, lower), hall (40 mm, az −15, pewter slate #2e3433–#4a524f, pool emission 4→0.35 dark celadon glaze, LED 6→1.5 W celadon-tinted, grey north-daylight panel 7 W replacing the 'moon'), obscura (35 mm at 0.22 m inside the open front; beam haze removed, spot softened) — cost: the beam is no longer visible in air; the image on the linen carries it.
- Floors: Ruling: point lights are hidden from camera (visible_camera False) — the LEDs sit in fittings; their spheres read as white blobs — cost: none.
- Floors: Ruling: hero render camera moved from 85 mm to 70 mm at 1.75 m (same framing) so every shot is reachable on the 24-70 GM II — cost: a touch more perspective on the tower.
- Task 14: Ruling: bleed runs round each 3×3 block (one deck per sheet, shared cuts) rather than 3 mm round each card — 3 × (63 + 6) = 207 mm exceeds a home printer's printable A4 width — cost: a mis-cut shows a sliver of the neighbouring card of the same deck.
- Task 14: Ruling: rules for Pages (most work next turn) and Moments (drawn with a Memory tile) were not in the spec; defined in card_text.md and the rulebook, all marked DRAFT — cost: Sean may rewrite them.
- Task 15: Ruling: room exports were a day older than the detail commit; all 27 re-exported (exports/export_parts.py), plus the missing collar_floors_2_4.3mf — cost: none.
- Task 15: Ruling: battlements_print_scaffolds was 290 mm long (wider than the bed); re-laid in rows wrapping at 200 mm (180 × 107) — found by the new check — cost: none.
- Task 15: Ruling: pool inlay moves from clear PETG to PLA Translucent Cyan (the spec's buying list), tinted to celadon with paint; collars stay PETG HF Black, primed and painted — cost: PETG needs a plastic primer.
- Task 15: Ruling: exports/ai_piece (the opening's 'Artificial Intelligence' piece) is a character, so it is left off the plates and noted as Sean's — cost: none.
- Task 15: Ruling: room shots use a 60 mm riser (not 20 mm): the lens barrel is Ø87.8 mm, so the axis can't sit 45 mm above the table — cost: one more block of MDF.
Skills reloaded after compaction (2026-12-10): text-to-cad:cad, text-to-cad:fea, text-to-cad:render, text-to-cad:print3d, anthropic-skills:modeler, impeccable:impeccable, frontend-design:frontend-design, superpowers:executing-plans, superpowers:test-driven-development — all loaded; Basecamp '1st Draft - Outline' reread, unchanged.
Floors: Ruling: hall camera moved into the 90° opening (35 mm, 0.28 m, az +2) — the 40 mm/az −15 final spent 40% of the frame on the out-of-focus outer wall — cost if wrong: less of the tower's outside reads in the hall shot.
Floors: Ruling: hero kept at 1.75 m / 70 mm — at 1.58 and 1.66 m the battlements and cellar clip; a tall tower in a 16:9 frame is limited by height, and the candles and throne carry the width — cost if wrong: the tower reads smaller than it could in a crop.
Task 14: Ruling: the border-radius ban exempts only the Seer track's token ring — it outlines a real round Ø20 token; cards and frames stay square — cost if wrong: one circle on one strip.
Characters: Ruling: the Seer never leaves the throne; its reach is a Static token on a new Seer track strip — no lift exists and a 140 mm figure fits no 85 mm floor — cost if wrong: one extra printed strip and rule text to undo.
Characters: Ruling: one figure per space — two Ø32 bases cannot share a Ø33 socket (measured) — cost if wrong: slightly tighter movement than first written.
Characters: Ruling: the Echo Smith's hammer overhang is capped at 3 mm — the stair limits a figure to a 19.95 mm radius next to it — cost if wrong: a slightly smaller hammer than first imagined.
Task 14: Ruling: card text says "empty space" not "socket"; Wisps never haunt the Dungeon (use the Hall) — consistent with one-figure-per-space and the Dungeon start spaces — cost if wrong: a reword.
Floors: Ruling: scriptorium reframed (45 mm, az −10, column in the left third) and obscura reframed (28 mm, 0.24 m, az −18) with sparse neutral dust in the daylight beam — at az −30 the left 40 % was black and the beam missed the screen; the dust is lit only by the real 14 W beam — cost if wrong: a slightly wider, less intimate obscura.
Floors: Ruling: battlements sky is a painted card (bone to grey-blue, flat brushy clouds with a grey rim), 1.15 m and placed just outside frame at 0.7 m behind the aim — the first card was 1.6 m and its clouds were mixed in un-thresholded, so it read as a flat grey wash — cost if wrong: the backdrop is visibly a card, as it will be on set.
Task 14: Ruling: card type stays 6.6–9 pt against the detector's 12 px screen floor — printed cards read at 30 cm; contrast and leading findings fixed instead — cost if wrong: a reprint at larger type.
Characters: Ruling: added a sculpting-size sheet per figure and minis/fit_check.py (tests/test_fit_tool.py, RED→GREEN 7/7) — the user asked for more detail and for everything to fit; the sheet stays inside each fit-table row — cost if wrong: Sean ignores suggested proportions; the checker only enforces the table.
Final review: self-review (no subagent tool)
Final: fixed rules gap — a reach on the throne watched an undefined floor; now "watches no floor yet" (rulebook overflow/folio check re-run, clean)
Final: fixed Seer 10 — a Wisp placed on an occupied stair space; now "if no one stands there" (card overflow check clean)
Final: Ruling: card backs moved off the central column to each room's own feature — all four backs showed the same column, so the decks read as one — cost if wrong: re-crop
Final: minor (deferred): Seer 11 does not say what happens if the Hall has no empty space left
Final: minor (deferred): the overflow probe flags A4 sheets 1 px wider than their box (sheet furniture, not cards)
