# 87 Twenty Strokes, Part 1 (score, written 2026-12-27 06:29 UTC run; for the first free slot after Hold Your Breath, ~14:31 UTC Dec 27, unless the Still On? P8 vote shows first -> P9 finale)

Fresh Part 1 in the top-3 shape (parent VISIBLE, in motion, touch from behind). Dad's private ritual: he rows us home across the lake
from Grandma's and counts every stroke out loud, twenty to our dock. A rower faces backwards, so Dad faces ME and sees what's behind me.
Tonight at nineteen he stops, lifts the oars out of the water... and the boat keeps moving, faster. Something wet touches the back of
my neck; Dad stares past my shoulder and won't say what he sees.
NEW location: rowboat on a night lake (new scene `rowboat`). NEW monster: the thing in the water pushing the boat. NEW proof: oars up
and dripping while foam slides past the hull. (Not Hull Knock: that was inside a moored boat's bunk; this is outdoors, moving, Dad visible.)

Hook (hookscore "other" 77.8 STRONG; alts: dont-other 87.0 "Don't look back. Dad stopped rowing, but your boat didn't." / 85.6 / 84.2,
only-knows 80.0 "Only your dad counts the strokes. Tonight he stopped at nineteen." Picked "other": by holds.csv other 33.6% vs dont-other
28.6% (worst) / only-knows 31.3%; breaks the only-knows -> dont-other alternation; hookvariety OK run of 1):
"Dad stopped rowing. Your boat didn't."  Card: DAD'S OARS ARE UP. (card_y 250, over the sky; hookframe r2 card 0.30 / below 0.70 / loop 0.083 OK)
Vote TURN AROUND / GRAB THE OARS.
Voice DRY: 9 lines, 70 words, est 37.3 s incl. end card; nothing guessed or spelled out; "rows" = ɹˈOz (not the argument "rows"),
"oars" ˈɔɹz, "nineteen" nˌIntˈin checked in voice.transcript. Setup 17 words (lint <= 18 OK).

## Six cues
- LIGHT: ONE motivated source = the oil lantern on the bottom boards between Dad's boots: warm up-light under his chin, jaw rim, oar
  shafts and the planks; it flickers (two sines). Fill = cool moon high right (rim on his head, broken reflection streak on the water).
  Home's dock light = a tiny warm point on the far shore right of his head ("still far").
- TEXTURE: plank ribs + lighter gunwale rails, knit beanie ribs, stubble beard, worn oar grips, red work gloves, film grain.
- DEPTH: foreground = my knees + red mittens on the gunwales + the wet grey hand; middle = Dad on the thwart, oars; background = black
  lake, moon streak, pine shore, dock light. Ripples + foam stream from the shore toward camera through all three.
- MOTION: rowing on RB_STROKE 1.6 s (eased drive/recovery, lean toward me at the catch, blades dip/splash), mouth counts on each stroke,
  boat surge + slow roll, ripples/foam speed = spd (tweened UP to 1.4 after the oars come out = the impossible part), oars rise (eased),
  drips fall with rings, eyes slide over my shoulder, hand slides in from bottom-left and squeezes on RB_SQ.
- EFFECTS: low lake fog, moon glints, drips + rings, breath puffs, flash + shake on the touch, red grade on the ask.
- SOUND (DONE 06:29): new `lake` bed (open-water air, hull gurgle 180-900 Hz wobbled at 3-5 Hz, small laps, one far loon-like call,
  CC0 creaks, LP 3 kHz) + new sfx `oar_stroke` (catch plunge, CC0 oarlock creak mid-drive, exit splash on the picture's splash) for
  shots 2-3 and `oar_drips` (plips on the picture's drip clock, 2 of 3 drips voiced) for shots 5-6. 12 s test: stroke -25 dB RMS,
  drips -23 dB RMS, clipping 0, spectrogram clean (nothing above ~4.5 kHz, no hiss block). Sting on the flash, auto hush.

## Shots
1. HOOK: oars up and dripping, Dad staring past my shoulder, wet hand at my shoulder (bottom-left), foam streaming. Card over the sky.
2. "Dad rows us home across the lake." wide, rowing, spd 0.6. oar_stroke.
3. "He counts every stroke out loud... Twenty to our dock." closer, mouth counting. oar_stroke.
4. "Tonight, at nineteen... he stopped counting." close on Dad, rowing eases to 0, stare begins.
5. "He lifted the oars out of the water." blades rise and drip. oar_drips.
6. "But we kept moving. Faster." low on the water/foam, spd 0.6 -> 1.4. oar_drips.
7. "Then... something wet touched the back of my neck." FLASH + shake + sting, hand slides in (peak ~60%).
8. "Dad's staring past my shoulder... and won't say what he sees." close on Dad's face.
9. "Do I turn around... or grab the oars?" = hook framing (loop), red. hold 0.4.

Caption: captions/87-twenty-strokes-part1.txt (detect 82.3 PASS / caption.py READY).
First comment (fccheck 82.9 PASS): "Dad's oars are still up and dripping on his jeans. Weird part? We passed Grandma's last buoy at 9:41 and the boat keeps speeding up, and he keeps mouthing twenty. Turn around or grab the oars? Drop one word. Part 2 goes with whatever wins."
YouTube title: "Dad stopped rowing. Your boat didn't #shorts"

## TODO before render (render once the backlog drops under 2, i.e. after Whistle Back P1 posts at 08:29)
- DONE 06:29: stills r1 -> r2 (up-blades pulled inward so the hook zoom keeps them; hook cam cy 0.56 + card over the sky; beanie off the eyes; flash shot reframed to keep Dad's head; foam stronger). stills-r2.jpg + hookframe-r2.jpg.
- DONE 06:29: animcheck shots 2 + 5: swing 1%, max step 0.0005 OK; strokes + counting mouth read in the contact sheet.
- Next run: look at the wet hand at phone size in the flash shot (maybe bigger/higher), and Dad's face in the red ask (red grade + lantern push it orange: dim lamp to 0.8 on the last shot if it blows out).
directed: yes (score)
