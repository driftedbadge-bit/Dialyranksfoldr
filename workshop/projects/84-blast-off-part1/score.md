# 84 Blast Off, Part 1 (score, written 2026-12-26 21:29 UTC run; for the first free slot after Treehouse Bell P2, ~05:29 UTC Dec 27)

Fresh Part 1 in the top-3 shape (parent VISIBLE and busy, touch from below/behind, while MOVING). Mom's private ritual: after
Saturday groceries she races our cart across the snowy lot with me in the kid seat and yells "blast off" at the last lamp.
Tonight, before she can, something under the cart says it in her voice; then a grey hand comes up through the bottom rack and
closes round my ankle while Mom keeps running and thinks I'm laughing.
NEW location: supermarket parking lot at night from the cart's kid seat, facing backwards at Mom (new scene `cartlot`).
NEW monster: the thing riding the cart's bottom rack (two pale eyes in the dark + a long grey arm). NEW twist: the ritual word is
said FIRST by the thing.

Hook (hookscore only-knows 84.2 STRONG; dont-other alts 85.6 "Don't kick. Mom's pushing the cart, but something's holding your
ankle." not used: it would be the 3rd dont-other in a row after Guess Who + Treehouse Bell P2; hookvariety only-knows run of 1 OK):
"Only your mom says blast off. Something under your cart said it first."
Card: MOM DIDN'T SAY IT. (card_y 620, over Mom's plain coat between her face and the handle). Vote KICK / TELL MOM.
Voice DRY: 8 lines, 67 words, est 36.3 s incl. end card, nothing guessed or spelled out.
hookframe r1: card 0.17 / below 0.22 (WARN, just under 0.25) / loop 0.121 OK.

## Six cues
- LIGHT: one motivated source type = the lot's sodium lamps (orange). Each lamp we pass sweeps a warm top light over Mom (CT_LAMP
  2.2 s clock) + rim on her arms; everything else falls to blue dark; the far store front is a dim cool backlight.
- TEXTURE: wire cart (seat flap grid, bottom rack), red plastic handle with highlight, quilted puffer, knit hat, snowy asphalt noise,
  film grain, snow lit orange.
- DEPTH: foreground = handle + Mom's gloves + my red boots + the bottom rack; middle = Mom; background = receding lamp posts, parking
  lines, parked cars, the store far off; fog between.
- MOTION: we roll BACKWARDS so lines and lamp posts stream away to the horizon; Mom's stride bob (CT_STEP 0.36 s), cart rattle,
  my boots swinging on the double stride; grey hand rises 0->1 (eased) and squeezes on CT_SQ; yell mouth eases open.
- EFFECTS: falling snow lit by the lamps, breath puffs (big on the yell), red grade on the voice line, flash + shake on the grab.
- SOUND: new `cartlot` bed (low lot wind, wheel rumble with wobble, quiet basket-rattle ticks 700-2200 Hz, Mom's running boots =
  CC0 snow footsteps on CT_STEP, faint 120 Hz lamp buzz). Bed measured: RMS -23 dBFS, energy under 1.2 kHz, nothing above ~6 kHz,
  no hiss block. Sting on the flash, hush before "Then...".

## Shots
1. HOOK: Mom running, mouth shut, both gloves on the handle; grey hand round my left boot; eyes under the rack. Card on her coat.
2. "After shopping, Mom races our cart to the car." wide, lot streaming away.
3. "At the last lamp, she yells... blast off." close on Mom, mouth opening, smiling eyes (the warm memory).
4. "Tonight she took a breath... and something under me said it first." mid, eyes fade in under the rack.
5. (voice mom, red) "Blast off." low close on the rack + eyes.
6. "Then... a cold hand closed around my ankle." FLASH + shake + sting, grey hand rises (peak ~60%).
7. "Mom's still running. She thinks I'm laughing." wide enough for Mom's smiling face AND the hand.
8. "Do I kick it off... or tell Mom?" = hook framing (loop). hold 0.4.

Caption: captions/84-blast-off-part1.txt (detect 81.5 PASS / caption.py READY).
First comment (fccheck 85.1 PASS): "Mom's still running and she hasn't looked down once. Weird part? We passed row F at 9:13 and the cart got heavier, like something climbed onto the bottom rack. Kick or tell Mom? Drop one word. Part 2 goes with whatever wins."
YouTube title: "Only Mom says blast off. Something under the cart said it #shorts"

## TODO before render (next in-between runs; render once the backlog drops under 2, i.e. after Guess Who posts at 23:29)
- DONE 22:29: Mom's face at the yell (shot 3): face/hat dim up to 24% under a full lamp, soft-knee on the face sweep, breath puff moved below the mouth (stills-r3.jpg).
- PARTLY DONE 22:29: grey hand lifted 40 px (CT_HAND_TOP 1270); hookframe below 0.22 -> 0.25, still WARN by a hair: try the rack lamp glint next.
- Animate-check the backwards stream (lines/lamps must move AWAY, eased with Mom's stride) on a 3 s test clip.
directed: yes (score)
- DONE 23:29: under-rack eyes now read as a face (r 9 -> 12, flattened, faint grey brow arc in the lamp light). hookframe below stays 0.25 (WARN by a hair; frame 1 clearly shows the grey hand on the boot below the card: accepted).
- RENDERED 23:29 -> videos/84-blast-off-part1.mp4 (33.4 s, 12.5 MB). check_animation: nothing broken, 19 shots avg 1.76 s, -15.8 LUFS peak -0.7. sound.report: clipping 0, hush 18.68 before the 19.3 sting (58%), HOT = sting/whoosh peaks only; spectrogram speech-shaped, no hiss block. Sheet check-sheet.jpg.
