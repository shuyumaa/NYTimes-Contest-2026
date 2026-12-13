# The characters of the Tower of 2026

Seven written portraits for Sean to design from. There are no pictures here on purpose. The figures
are yours to draw, sculpt and print; this is the brief a sculptor would want before the first
sketch. Each portrait is tied to a line of the script ("1st Draft - Outline" in Sean's Wonderland),
to a room and its chapter palette, and to the exact space it has to fit.

The paints named are the ones on the buying list in `docs/painting.md`. Every size in the fit table
was measured from the modelled tower by `tests/check_figure_fit.py`. Keep to your row and the figure
fits wherever the game can put it. Everything else here is a suggestion you can overrule.

---

## The fit every figure shares

| Figure | Where it stands | Base | Tallest | Widest |
| --- | --- | --- | --- | --- |
| The Faceless Seer | the throne seat, all game | Ø60, one 5 × 2 mm magnet | 140 mm | 62 mm |
| The Apprentice | a cellar start space, then every floor | Ø32, one 5 × 2 mm magnet | 45 mm | 38 mm |
| The Blank Piece | beside the tower, then the plinth (or a cellar start space) | Ø32, one 5 × 2 mm magnet | 45 mm | 34 mm |
| The Echo Wisps | any floor; never the Dungeon | Ø32, one 5 × 2 mm magnet | 25 mm | 30 mm |
| The Echo Smith | the Hall, floor 1 | Ø32, one 5 × 2 mm magnet | 52 mm | 38 mm |
| The Archivist | the Scriptorium, floor 2 | Ø32, one 5 × 2 mm magnet | 50 mm | 34 mm |
| The Obscura Keeper | the Obscura, floor 3 | Ø32, one 5 × 2 mm magnet | 58 mm | 38 mm |

"Tallest" runs from the underside of the base to the highest point, and "widest" is the widest the
figure gets at any height, measured across the base centre.

**What the numbers come from**
- **Sockets.** Each floor has eight Ø33 mm sockets, 2 mm deep, on a 64 mm ring round the spindle
  (`SOCKET_D`, `SOCKET_R`), with a 6 × 3 mm magnet under each one. A Ø32 base (`PIECE_BASE_D`) has
  0.5 mm of play.
- **Height on the floors.** With the floor above turned to any of its eight clicks, 85 mm is clear
  above every socket. Nothing in the game needs more than 58 mm, so there is room for a raised hand.
- **Width on the floors.** On the sockets nearest the stairs, the steps begin 19.9 mm from the
  socket centre, so a figure wider than about 39 mm hits them. Next-door sockets are 49 mm apart,
  centre to centre, so two 38 mm figures stand side by side with room to spare.
- **The cellar.** The four start spaces sit at the back of the Dungeon, 86 mm from the spindle, sunk
  2 mm into the slab, each with its own 5 × 2 mm magnet (a 5.2 × 2.2 mm pocket). Floor 1's disc
  passes 47.3 mm above the bottom of the recess. That is why anything that can start there stays at
  or under 46 mm (`PIECE_MAX_H`).
- **The throne.** The seat recess is Ø60.5 × 2.5 mm, 26 mm above the tabletop. The arms rise 15 mm
  above the seat, 31.5 mm either side of its centre. The back stands 35 mm behind the centre and
  rises 75 mm above the seat to its gable. That leaves a column 62.7 mm wide over the whole seat.
  The throne faces 35° off straight, towards the cellar door and the camera.
- **Magnets.** Every base magnet sits dead centre and flush with the underside. Glue the first one
  in, then test each later one against it, so every figure attracts every socket. Mark the outward
  face of the loose magnets with a dot of paint before you start.
- **One figure per space.** Two Ø32 bases cannot share a Ø33 socket, and the rules now say so.

**Printing, for all of them.** Print at 0.08 mm layers with the 0.2 mm nozzle (the spec's camera
rule: at closest focus a 4K pixel is 0.03 mm). Thin parts stay at 1.2 mm or more: cloth hems, page
tiles, wing edges and fingers. Anything that sticks out sideways starts from the body at 45° or
better, or prints as its own part and is pinned on with a 1 mm brass rod. Prime grey, then black on
anything that will end up dark.

**The cast as a set.** Put them in a row before you paint and squint. They should read from across
the table as seven different outlines: a tall square slab (the Seer), a small figure in mid-step
(the Apprentice), a plain upright knob (the Blank Piece), four thumb-sized leaning points (the
Wisps), a low wide wedge (the Smith), a tall thin stoop (the Archivist), and a tall straight figure
with something held at arm's length (the Keeper). If any two look alike in silhouette, push the
difference until they don't. In value, the Seer and the Wisps are the palest cloth in a dark room.
The Apprentice is the warmest thing in every room it enters.

---

## The Faceless Seer

*The boss, and secretly the AI. 140 mm. The throne in the Dungeon. The opening and Chapter 1.*

**The script:** "I open the printer's door and retrieve my first game piece: Artificial
Intelligence." And from Chapter 1: "Having access to answers doesn't mean understanding everything."

**Who it is.** The first thing the printer makes, and the only figure that never moves. The Seer
doesn't chase anyone. It sits, it is asked things, and it answers. Its menace is that it is always
helpful.

**Silhouette and posture.** Seen from the cellar door it is a cloth thrown over something square. One
long drape falls from a pair of level shoulders that are a little too wide for a person, straight
down to the seat with no waist and no knees showing. It does not lean. It sits the way a machine
sits on a desk, square to the throne, facing exactly where the throne faces. Picture it in four
views:
- **Front:** a tall, flat-sided slab of cloth, the mirror where a face should be, and two hands
  resting on a glass sphere in the lap.
- **Side:** much thinner than the front suggests, as if the cloth hangs over a frame rather than a
  body. The hood juts forward over the mirror like the lid of a scanner.
- **Back:** the drape falls in one plane against the throne back. Above the hood, the wire crown
  carries its letters. Seen from here, the four-point star hidden among them faces you.
- **Top:** a rectangle with rounded corners, the hood a shallow tunnel.

**Materials and textures.** The drape is heavy unbleached cotton, the kind used for dust sheets. It
carries the grid of creases you get from cloth stored folded for years, each crease a raised
ridge about 0.4 mm proud. At the shoulders something hard and regular presses through: a straight
edge, a corner, the outline of whatever it covers. The sphere in the lap is glass as thick as a lab
flask, with a seam round its equator where two halves were joined. It isn't crystal and has no
facets.

**The face.** There isn't one. The hood opens onto a flat, slightly dished mirror, polished but not
new, its rim scuffed dull as if wiped with a sleeve a thousand times. Whoever leans in to look sees
themselves, a little smaller and a little bent. Make the mirror a separate disc of clear or silver
PLA pressed into the hood, so you can paint the hood without masking it.

**Hands.** Seven fingers on each hand, each a slightly different length, laid out in order like
drill bits in a case. They rest on the sphere without gripping it. If you pose one finger, lift it
a few degrees: the Seer never moves a whole hand.

**What it carries.** The glass sphere, and the crown. The crown is not floating runes. It is a thin
wire hoop standing a finger's width clear of the hood on three wire stalks. Small flat tin tiles
hang from it, cut in the same blocky alphabet carved into the throne's back. Read clockwise, the
tiles say *ask*, *void*, *answer*: the throne's own words, worn as a hat. One tile is the
four-point star. The same star is cut into the back of the throne, 66 mm up, where only someone
walking round it would find it. Hang it at the back, turned edge-on, so it disappears among the
letters from the front.

**How the light falls in the Dungeon.** The two tallow torches put a soft gold edge on the near side
of the drape and leave the far side in soot. The grey daylight that comes down the stair catches
the mirror and makes it the coldest bright thing in a warm room. The sphere and the mirror can
carry their own light: a neutral white LED in the base, never blue, so nobody mistakes it for
magic. It is a lamp, and it looks like one.

**Palette (the Dungeon: tallow and soot).** Drape: Stone Grey 70.884 over black primer, a raw umber
wash, then bone drybrushed on the crease ridges only, so the grid shows. Hem: moss green in the
bottom 5 mm where the seat is damp, soot pigment on the torch side. The hard shoulder edge:
gunmetal and a black wash. Crown wire: gunmetal. Tiles: old gold, dark brown wash, the star in bone
so it reads only up close. Mirror: gloss varnish over silver, the rim dulled with raw umber. The one
accent is dark brick red: a single row of hand stitches along the hem.

**Wear, smell, sound.** Dust in every horizontal crease, thickest on the shoulders. It smells of a
linen cupboard and a warm power supply. It makes no sound at all, except a faint fan hum you only
hear once you notice it.

**In the game.** The board plays it. The Seer never leaves the throne: what climbs is its reach, a
Static token on the Seer track, set on the floor it is watching. After each Seer card, every hero on
that floor or below takes 1 Static. At 6 Static the reach jumps to that hero's floor and the hero
goes back to the Dungeon. It never reaches the Battlements, and it never loses. It just gets closer.

**For the opening shot.** This is the piece Sean lifts out of the printer in the first minute. The
camera will see it grey and unpainted, still on the plate. So the shape has to hold up with no
paint at all: the crease grid, the scuffed mirror rim, the seven fingers. Print the body in one
piece, upright, so the moment of lifting it out is real.

**Fit and build.** Ø60 base, 5 × 2 mm magnet dead centre, into the Ø60.5 × 2.5 mm recess. Keep
everything inside a Ø62 column. The arms grip the first 15 mm above the seat, and the throne back
stands 35 mm behind the centre up to 75 mm. If you light it, make the base 8 mm thick: a CR2032 cell
in a pocket above the magnet, a slide switch under the hem at the back, and the LED up the core of
the body into the hood. Print the sphere and the mirror in clear PLA. Print the crown separately
and pin it on, in brass wire or a 1.2 mm printed hoop.

**Steer away from:** a robe with a cowl and nothing in it, glowing eyes, purple or blue light, a
crystal ball on a claw stand. It is a covered machine being polite.

---

## The Apprentice

*You. The player's piece. 45 mm. Starts in the Dungeon. The question the whole film asks.*

**The script:** "I am staring at my computer screen, thinking about a question I cannot quite
answer." And the central question: "What if growing up isn't about finding the missing piece, but
more of realizing that we can design our own game?"

**Who it is.** Sean, more or less, at the size of a thumb. Not a hero: someone halfway through
working something out.

**Silhouette and posture.** Small, caught mid-step on a stair that isn't there. The weight is on the
back foot and the front heel has just lifted. The head is turned a few degrees towards one
shoulder, towards the map in their hand, not the way ahead. From across the table the outline
should be three shapes: a short cloak that stops above the knee, a satchel so full it drags one
strap off the shoulder, and one elbow out where the hand holds a pencil.
- **Front:** map held open against the chest, pencil hand half raised, face down at the paper.
- **Side:** the step reads here. Back leg straight, front knee bent, the satchel bulging behind the
  hip.
- **Back:** the cloak's hem lifted a little by the step. Rolled sheets stick out of the satchel flap.
- **Top:** the pencil and the curl of the map are the furthest points. Keep both inside the 38 mm
  circle.

**Materials and textures.** The cloak is felted wool, thick enough that its edge is rounded, never a
knife edge: print the hem at 1.4 mm. The satchel is canvas with a leather flap that has been
folded back so often it has a pale crease. Soft leather boots, scuffed white at the toes. Nothing
on this figure is metal except the satchel buckle and the ferrule on the pencil.

**The face.** The only fully human face in the game, so it must read at 45 mm. Eyes down at the map,
mouth slightly open, as if about to say "wait". No heroic chin, no smile. Push the brow and the nose
a little harder than looks right, or the face disappears under paint.

**Hands.** One hand pins the map open against the chest, thumb on the curl. The other holds the
pencil half raised, not yet drawing. That half-gesture is the whole character: the line is not
drawn yet.

**What it carries.** The unfinished map: a scroll with the lower third blank and a few lines that
stop in the middle of nowhere. The satchel is stuffed with rolled sheets, and one corner sticks out
with something drawn on it you can't quite make out. That corner is a good place to hide a tiny
drawing of the tower.

**How the light falls.** It starts in the Dungeon, where the torches give it a warm gold rim on one
side. Each floor relights it: pool celadon from below in the Hall, candle gold in the Scriptorium,
the daylight beam in the Obscura, and on the Battlements flat overcast light from everywhere, where
for the first time it has no shadow to stand in.

**Palette (the traveller, who belongs to no single room).** Cloak: leather brown with a dark brown
wash, drybrushed lightly with bone. Satchel: bone with a raw umber wash, the flap in oak brown. Map:
bone, ochre at the edges for age, lines in black thinned to a grey. Skin: your own mix, warm and
matte. One small thing in celadon, the pencil's end or a scarf, so the Apprentice carries a trace of
the Hall, the first floor it climbs through.

**Wear, smell, sound.** Graphite on the fingertips and smudged along the map's edge. It smells of
pencil shavings and wet wool. It sounds like paper being rolled and unrolled.

**In the game.** The starting piece, on a cellar start space. Each turn it turns one floor, moves up
to two spaces or climbs from the stair space, then takes the room's action. Everything else in the
game happens to this figure.

**Fit and build.** Ø32 base, 5 × 2 mm magnet. No taller than 45 mm, because it starts under floor 1's
disc. Print the body upright and the pencil arm as a separate part pinned at the shoulder, so the
pencil doesn't need supports.

**Steer away from:** a sword, a staff, a hood that hides the face, a heroic stance. This is someone
thinking, not someone fighting.

---

## The Blank Piece

*The missing piece. 45 mm. Waits beside the tower, then goes on the empty plinth. Chapter 4 and the
ending.*

**The script:** "Maybe growing up isn't about finding the missing piece. Maybe it's about realizing
that the game was never meant to have just one way to play."

**Who it is.** A game piece nobody finished. It is the only figure that is still raw material.

**Silhouette and posture.** A pawn's proportions with none of the carving: a base, a body that
narrows, a head. The planes are knocked out with a chisel and left. Broad flat facets meet at
uneven ridges, and one side is more worked than the other, as if the carver was called away. It
stands bolt upright, and it is the only figure that faces nowhere.
- **Front, side and back:** nearly the same, which is the point. Make the "more worked" side the one
  the plinth turns towards the camera.
- **Top:** one flat facet about 12 mm across, the flattest surface on any figure.

**Materials and textures.** One block of fine pale limestone, the same honey stone as the
Battlements. Chisel marks run in short parallel strokes across each facet, a different direction on
each one, about 0.3 mm deep. A pencil line runs round the base where the carver meant to cut it
shorter and didn't.

**The face.** None, and that isn't the Seer's kind of none. The Seer hides a face behind a mirror.
The Blank Piece simply hasn't been given one. The flat top facet is there so that, in the ending,
Sean can draw on it with a pencil on camera.

**Hands.** None. It is held, not holding.

**What it carries.** Nothing, except a little stone dust in the lowest chisel grooves.

**How the light falls on the Battlements.** Thin overcast morning with no direction, so every facet
is a slightly different grey-gold and none of them is in shadow. It looks the same from every
side, which nothing else in the tower does.

**Palette (the Battlements: overcast limestone).** Stone Grey 70.884 and ochre, three to one. Dark
brown wash only in the chisel grooves, then a heavy bone drybrush so the ridges almost glow. One
fleck of the orange lichen from the Battlements paving near the base, as if it has been waiting on
the roof for a while. Matte varnish only.

**Wear, smell, sound.** Fingerprints in the stone dust. It smells like a mason's yard after rain. Set
down on wood, it makes one short dull knock.

**In the game.** Out of play until the end. When every hero stands on the Battlements, the players
turn to the blank last page of the rulebook, decide together what winning means, and set the Blank
Piece on the plinth's Ø33 socket. The missing piece is the one the players make.

**Fit and build.** Ø32 base, 5 × 2 mm magnet. At most 45 mm, in case you choose to start it in the
cellar. Print upright with no supports. The facets are the point, so don't sand them away.

**Steer away from:** anything that makes it look like a crown, a key or a trophy. It is unfinished,
not hidden treasure.

---

## The Echo Wisps (four)

*The Seer's minions. 25 mm each. Sent onto floors by Seer cards. Chapter 1.*

**The script:** "Having countless possibilities doesn't necessarily make choosing easier."

**Who they are.** Small copies of the Seer's drape, left standing in your way. They don't attack.
They are there, wherever you were going to go.

**Silhouette and posture.** Thumb-high hooded shapes, each leaning at a slightly different angle, so
the four never line up, like notifications stacking on a screen. The hood is drawn up into a soft
point, but keep it blunt: a rounded tip, not a flame.
- **Front:** a hood opening with a tiny mirror in it.
- **Side:** each one leans 5°, 9°, 12° and 16°, numbered by lean.
- **Back:** plain cloth with the Seer's crease grid, smaller.
- **Top:** a teardrop, the point towards the direction of lean.

**Materials and textures.** The same unbleached cotton as the Seer, but thin: the top third lets
light through. Below that the cloth thickens and darkens into the base. No feet, no hem on the
floor, just cloth meeting the base.

**The face.** A lentil-sized flat mirror disc inside each hood. A row of Wisps on a floor shows you
four small copies of yourself, each a little off.

**Hands.** None. The sleeves, if any, end in folds.

**What they carry.** Nothing.

**How the light falls in the Hall.** Lit from below by the pool, the thin tips take the pale
green-grey and the bodies stay pewter. Moved into a warm room, the tips go honey. They take the
colour of wherever they are put, and that's what is wrong with them.

**Palette (the Hall: pewter and celadon).** Bodies: Neutral Grey 70.992, blue wash, a Blue Grey
70.943 drybrush. Tips: clear PLA left bare inside, the outside dusted with celadon. Mirrors: silver
under gloss varnish. Number them 1 to 4 in bone under the base, never on the front.

**Wear, smell, sound.** Clean, unlike everything else in the tower. A faint smell of ozone. In the
film, four very quiet message chimes, slightly out of time.

**In the game.** Seer cards send them onto empty spaces. A space with a Wisp is blocked: you can't
stop there or pass through. They are never sent into the Dungeon.

**Fit and build.** Ø32 base, 5 × 2 mm magnet. 25 mm tall, no wider than 30 mm. Print in two colours
on the AMS, clear PLA for the top third and grey below, so the tips glow without paint.

**Steer away from:** ghosts with faces, candle flames, anything cute. They should be slightly
boring to look at, which is worse.

---

## The Echo Smith

*Guardian of floor 1, the Hall of Echoes. 50 mm. Chapter 1.*

**The script:** "AI represents an extraordinary opportunity, not necessarily an enemy." And: "I can
even use technology to help design and produce parts of my own board game."

**Who it is.** The one in the tower who uses the tool and knows it. The Smith cuts the same letters
the Seer wears in its crown. The tiles come from somewhere: here.

**Silhouette and posture.** Broad and low, squared up beside the scrying pool, knees bent, shoulders
rolled forward over the work. The outline is all forearms and apron, a wedge wider at the shoulders
than at the base. Where the Seer sits still, the Smith is always mid-stroke: the hammer drawn back
over the shoulder, the body coiled to bring it down.
- **Front:** mask pushed up on the forehead, face tilted down at the work in the left hand.
- **Side:** the coil reads here. The hammer is behind the head and the weight is on the front foot.
- **Back:** the apron strings crossed, a pair of tongs hooked in the belt.
- **Top:** the hammer head is the furthest point back, and the shoulders the widest point. Keep both
  inside 38 mm: the hammer may hang over the base edge by 3 mm, no more.

**Materials and textures.** A thick leather apron, cracked across the lap and pocked with small
round burns. Under it, rough linen with the sleeves shoved up. The mask is a plain curved plate of
beaten pewter with two narrow eye slits, held on by a strap that has worn a groove in the hair. The
hammer head is a block of pale glass bound in two iron straps: the spec's "hammer of light", made
real by the pool's light passing through it.

**The face.** The mask is a tool, like a welder's shield, pushed up on the forehead. Under it, a tired
face concentrating, with pool light on the cheekbones and a line between the brows.

**Hands.** Big and scarred, the knuckles pale. The left hand steadies a half-cut letter tile on the
pool's rim with three fingers, the thumb tucked well clear of the hammer's path. It is a gesture of
control, the opposite of the Seer's seven idle fingers.

**What it carries.** The glass hammer. Tongs in the belt. One tin tile, half cut, the strokes still
bright: a letter from the throne's alphabet.

**How the light falls in the Hall.** The pool lights the Smith from below and to one side: green-grey
under the jaw, along the forearms and through the hammer glass. The grey north daylight from the
open front gives the apron's top edges a cool highlight. No warm light touches this figure.

**Palette (the Hall: pewter and celadon).** Mask and hammer straps: Neutral Grey 70.992, black wash,
silver only on the hammered dents. Apron: leather brown, black wash, drybrushed with Blue Grey
70.943 so it belongs to the cold room. Shirt: bone washed grey. Hammer glass: clear PLA with Tamiya
Clear Blue X-23 thinned until it barely tints, and a dusting of celadon. The tile: gunmetal with the
fresh cuts in bone, left unwashed so they read.

**Wear, smell, sound.** Stone dust in the apron creases and a grey film on the boots. Hot metal and
wet stone. The sound is a clear tap, not a clang: glass on stone.

**In the game.** When a hero draws an Answer in the Hall while the Smith is on that floor, the
Answer adds no Static. Power, used beside someone who knows the tool.

**Fit and build.** Ø32 base, 5 × 2 mm magnet, on any Hall socket. 52 mm with the hammer up. Print the
hammer arm separately, pinned at the shoulder, and the hammer head in clear PLA.

**Steer away from:** a dwarf, a beard down to the belt, an anvil, sparks. This is a craftsperson at
a bench, not a forge in a fantasy film.

---

## The Archivist

*Guardian of floor 2, the Scriptorium. 50 mm. Chapter 2.*

**The script:** "Reading and writing often needs patience, interpretation, and reflection." And:
"revisiting something I wrote and realizing my perspective had changed."

**Who it is.** Someone who has read the same book long enough to disagree with it, including the
parts they wrote themselves.

**Silhouette and posture.** Tall, narrow and bent over a book held close, as if short-sighted, with
the curved spine of someone who has read standing up for forty years. The robe hangs straight from
the shoulders, then from the waist down stops being cloth and becomes paper: overlapping sheets laid
like roof tiles, each with its free corner curled a little.
- **Front:** the book open at the chest, the face bowed over it, lenses pushed up on the head.
- **Side:** the stoop reads here, a long shallow curve from base to crown, like a reed.
- **Back:** the page tiles at their best. Some carry lines of writing, most are blank, a few are
  crossed through.
- **Top:** the narrowest figure in the tower. Keep it inside 34 mm.

**Materials and textures.** Undyed wool above the waist, gone soft and grey-brown. Below, vellum
tiles of uneven thickness, a few ruled, a few with words. A chain of dark iron runs from the belt to
the book, its links worn bright where they rub. Round wire-rimmed reading lenses sit on the head,
forgotten.

**The face.** Old, lined and calm. The eyes nearly closed, reading the same line for the third time.
A smudge of ink on one cheekbone.

**Hands.** Long fingers stained with ink. One hand holds the book open against the chest. The other
has a finger inside a second, closed book, keeping a place for later.

**What it carries.** The chained book, open. Its pages are in two inks and one hand: the old text,
and in the margins, newer notes that argue with it. Both are the Archivist's own writing, years
apart. A quill tucked into the belt.

**How the light falls in the Scriptorium.** The three beeswax candles on the candelabrum throw low
gold light from one side, catching the curled corners so each page tile gets its own small
highlight. The overcast light from the slit window lays a pale cool line along the top of the head.
Shadows here are soft and brown, never black.

**Palette (the Scriptorium: beeswax and vellum).** Wool: raw umber, dark brown wash, drybrushed
with ochre and then bone. Page tiles: bone, an ochre glaze darkening towards the hem, dark brown
wash in the overlaps. Writing in black thinned to a grey, and one crossed-out word in dark brick
red. Chain: gunmetal, black wash, a touch of rust pigment. The only bright colour is a ribbon marker
in ochre hanging from the book, the weld yellow of the Scriptorium rug.

**Wear, smell, sound.** Candle-wax drips on one shoulder, scraped off and not quite gone. Beeswax,
old leather and iron-gall ink. The sound of a page turning very slowly.

**In the game.** A hero who reads in the Scriptorium while the Archivist is on that floor gains one
extra Insight. Insight cancels Static and lets you look at the next Seer card.

**Fit and build.** Ø32 base, 5 × 2 mm magnet, on any Scriptorium socket. 50 mm. Page tiles at least
1.2 mm thick. Print upright. The tiles overlap downwards, which prints without supports if each one
starts from the tile above it at 45° or steeper.

**Steer away from:** a monk with a tonsure, a long white beard, a candle on the head. This is a
reader, not a wizard.

---

## The Obscura Keeper

*Guardian of floor 3, the Camera Obscura. 55 mm. Chapter 3.*

**The script:** "there is a difference between knowing something and experiencing it." And: "these
experiences don't necessarily provide definitive answers. Instead, they gradually change what I
value."

**Who it is.** Someone who has spent a life waiting in the dark for an image to come up.

**Silhouette and posture.** The tallest guardian and the straightest. It stands like someone
holding a light meter, a lantern held out at arm's length in front, and a pair of broad wings folded
flat down its back like a coat carried over the shoulders. The wings are moth wings, not butterfly:
blunt at the tips, furred along the leading edge, and banded in dull rings that echo the iris blades
of a lens.
- **Front:** lantern out, the other hand raised palm-forward: wait, don't open the door yet.
- **Side:** the folded wings make a long flat shape behind, the lantern a short one in front. The
  figure balances between them.
- **Back:** the wing bands at their best, two half-rings meeting at the spine.
- **Top:** the lantern is the furthest point forward. Keep it, the raised hand and the wings
  inside 38 mm.

**Materials and textures.** A darkroom smock of heavy cotton, stained at the cuffs in pale tide-mark
rings. The wings are thin and matte, with the texture of felt or of moth dust, and sunk veins. The
lantern is half camera and half lamp: a brass body, a ground-glass lens in front, and a little
pleated leather bellows behind.

**The face.** A soft hood pulled forward to keep out stray light, but not faceless. From the right
angle, a pair of large, dark, attentive eyes.

**Hands.** Thin cotton gloves. One hand holds the lantern out, the other is raised a little, palm to
the viewer.

**What it carries.** The lens lantern, lit. A strip of film negatives hanging from the belt, the
frames too small to read. A pair of brass print tongs. Hooked over the belt, a print still in its
tray, the paper blank: the image hasn't come up yet.

**How the light falls in the Obscura.** The daylight beam from the lens port cuts across the room
behind it onto the linen screen, so the Keeper is mostly a silhouette against the projected image.
Its own lantern lights its face and gloves from below, warm against the cool beam. The dim red
safelight puts a thin red rim on the far wing edge.

**Palette (the Obscura: mulberry darkroom).** Smock: deep violet and Neutral Grey 70.992, one to two,
violet wash, a very light bone drybrush. Wings: mulberry, mixed from deep violet with a little dark
brick red, then bands of raw umber and bone stippled on, the veins washed dark brown so they read.
Lantern: old gold, dark brown wash, clear PLA lens with Tamiya Clear Yellow X-24 inside. Gloves:
bone. The cuff stains: an ochre glaze laid in rings.

**Wear, smell, sound.** Silver-white chemical tide marks on the smock and spots of fixer on the
boots. Vinegar and warm brass. The soft click of a shutter, and a print sliding into a tray of water.

**In the game.** In the Obscura, a hero can discard any card or token to take a Memory tile and draw
a Moment. When the Keeper is on that floor, it costs nothing. Memory tiles hold real stills from
the film.

**Fit and build.** Ø32 base, 5 × 2 mm magnet, on any Obscura socket. 58 mm with the lantern raised. Print
the wings flat as separate parts, at least 1.6 mm thick, each keyed on a D-shaped peg so it can only
go on at one angle. If the lantern is lit, make the base 7 mm thick: a CR2032 pocket above the
magnet, the wire up the lantern arm, and a warm white LED behind the clear lens. The light has to
come from the lantern, because the lantern is a lamp.

**Steer away from:** fairy wings, glowing eyes, a crystal in the lantern. This is a photographer,
not a spirit.

---

## Sizes to sculpt to

The portraits say what each figure is. These say how big each part of it is, so you can block a figure
out at the right size before you sculpt anything. Every height is measured up from the underside of
the base, the same way the fit table measures. Widths are measured across the body, front view. They
are a starting point, not a rule. Only the fit table is a rule. Move a shoulder or a hand as you like,
as long as you stay inside your row.

Two numbers hold for every Ø32 figure. The base is 3 mm thick, with the magnet pocket 5.2 mm across
and 2.2 mm deep in the middle of the underside. And the smallest thing that survives printing and
handling is 1.2 mm thick. A finger, a page edge or a strap thinner than that will snap off the
first time someone picks the figure up.

**The Faceless Seer** (seated, 140 mm, Ø60 base 4 mm thick)

| Point | Height | Width |
| --- | --- | --- |
| Top of the base, where the seat recess lets it sit 1.5 mm proud | 4 mm | Ø60 |
| The sphere's centre, in the lap | 34 mm | sphere Ø24 |
| Top of the throne arms; the drape must clear them | 17.5 mm (15 mm above the seat) | 62.7 mm between them |
| The level shoulders, with the hard edge pressing through | 98 mm | 58 mm, wider than a person |
| The mirror's centre, in the hood | 108 mm | Ø22 disc, dished 1 mm |
| Top of the hood | 122 mm | 34 mm |
| The crown hoop, on three 8 mm stalks | 131 mm | hoop Ø40, wire 1.2 mm |
| The tallest tile | 140 mm | tiles 5 × 6 × 1.2 mm; the star 6 mm |

The fingers are 1.6 mm thick and 9 to 13 mm long, seven to a hand, each a little longer than the one
before. The crease ridges stand 0.4 mm proud and run 6 to 8 mm apart, like a sheet folded in eighths.
From the side the body is only 30 mm deep at the shoulders: thin, as if the cloth hangs on a frame.

**The Apprentice** (45 mm, about six heads tall: a person, slightly young)

| Point | Height | Width |
| --- | --- | --- |
| Top of the base | 3 mm | Ø32 |
| The cloak hem, above the knee | 17 mm | 20 mm, the step spreading it |
| The satchel's bottom corner, behind the hip | 19 mm | satchel 10 × 8 × 4 mm |
| Belt line | 23 mm | 10 mm |
| Shoulders | 33 mm | 13 mm |
| Eye line, looking down at the map | 39 mm | the head 6.5 mm wide |
| Crown of the head | 45 mm | the head 7 mm tall |

The map is 14 mm wide and 1.2 mm thick, held at chest height with its lower third blank. The pencil
is 7 mm long and 1.2 mm thick, its hand 4 mm out from the chest. The stride puts the two feet 9 mm
apart, front to back. Push the brow 0.3 mm further than looks right: the face is 5 mm high.

**The Blank Piece** (45 mm, a pawn the carver stopped on)

| Point | Height | Width |
| --- | --- | --- |
| Top of the base | 3 mm | Ø32, with the pencil line 1 mm up |
| Widest part of the body | 8 mm | 24 mm |
| The neck | 30 mm | 11 mm |
| Widest part of the head | 37 mm | 16 mm |
| The flat top facet | 45 mm | 12 mm across |

The facets are 6 to 10 mm wide. No two meet at the same angle. Chisel marks run across them 0.3 mm
deep and 1.5 mm apart. Break the joint between body and head a little off centre, so it looks carved
by hand rather than turned.

**The Echo Wisps** (four, 25 mm each)

| Point | Height | Width |
| --- | --- | --- |
| Top of the base | 3 mm | Ø32 |
| The hem, where the hood flares | 6 mm | 18 mm |
| The hood opening's centre | 15 mm | opening 7 mm, mirror Ø3.5 |
| The tip | 25 mm | leaning 5°, 9°, 12° and 16° |

At 16° the tip moves 6 mm off centre, well inside the 30 mm limit. Lean each one in a different
direction from its base's magnet dot, so a row of four never lines up.

**The Echo Smith** (52 mm with the hammer up, crouched)

| Point | Height | Width |
| --- | --- | --- |
| Top of the base | 3 mm | Ø32 |
| Knees, bent | 13 mm | feet 14 mm apart, side to side |
| Bottom of the apron | 16 mm | 22 mm |
| Shoulders, the widest part | 34 mm | 24 mm |
| Eye line, tilted down to the work | 39 mm | the head 8 mm wide |
| The mask, pushed up | 44 mm | 9 mm, 1.2 mm thick |
| The hammer head, drawn back | 47 to 52 mm | glass block 6 × 6 × 9 mm, two straps 1.2 mm |

The hammer handle is 2 mm thick and 14 mm long. Its head may hang over the back of the base by
3 mm, no more: that keeps it inside the 38 mm limit and clear of the stair. The left hand rests 22 mm
up on an imaginary rim, holding a tile 5 × 6 mm with its cut strokes 0.4 mm deep.

**The Archivist** (50 mm, stooped)

| Point | Height | Width |
| --- | --- | --- |
| Top of the base | 3 mm | Ø32 |
| The robe hem, touching the base | 4 mm | 18 mm |
| The chained book, held close | 33 mm | open 12 × 9 mm, 2 mm thick |
| Shoulders, rounded forward | 38 mm | 14 mm |
| The bowed head, eye line | 44 mm | 6.5 mm |
| The lenses pushed up on the crown | 50 mm | two rims Ø3, wire 1.2 mm |

The stoop moves the head 7 mm in front of the base centre. Keep the book's spine and the head on the
same side, or the figure tips. The chain's links are 2 mm long in 1.2 mm wire. The page tiles
overlap downwards, each 1.2 mm thick and 4 × 5 mm.

**The Obscura Keeper** (55 mm standing, 58 mm with the lantern raised)

| Point | Height | Width |
| --- | --- | --- |
| Top of the base | 3 mm | Ø32 |
| The coat hem | 9 mm | 17 mm |
| The folded wings' lower tips, behind | 14 mm | wings 30 × 14 mm, 1.6 mm thick, banded like iris blades |
| The lantern, held at arm's length | 30 mm (raised: 49 mm) | 7 × 7 × 10 mm, centre at most 15 mm from the base centre |
| Shoulders | 40 mm | 15 mm |
| The hood, pulled forward | 55 mm | 10 mm |
| The raised lantern's ring | 58 mm | ring Ø4, 1.2 mm |

The palm-forward hand is 4 mm across and stands 6 mm in front of the chest. The tray of prints at
the hip is 8 × 6 mm with one blank print on top. Key the wings on D-shaped pegs 2 mm across, so each
one goes on at one angle only.

**When a figure is modelled,** check it before you print the good one:

```bash
python3 minis/fit_check.py "The Apprentice" minis/apprentice/apprentice.stl
```

It reads the figure's row from the fit table above and measures your file against it: the base
diameter, the height, the widest reach from the base centre at any height (a hammer or lantern held
out counts), and whether the magnet pocket is there. It prints PASS or FAIL for each, with the
measured number. Export in millimetres, standing upright, base flat.

---

## What is left for you

These are your decisions, and nothing in the tower forces them:
- The Apprentice's face. It could be yours.
- Whether the Seer and the Keeper's lantern light up (the bases above allow for it).
- The letters on the Seer's crown and the Smith's tile. The throne already carries *void*,
  *mirror*, *echo*, *ask* and *answer*.
- What the Blank Piece becomes in the ending, drawn on its top facet on camera.

When a figure is ready, export it as a 3MF into `minis/<name>/`. The print sheet's character slots
are waiting for those files.
