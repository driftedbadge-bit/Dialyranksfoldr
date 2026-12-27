# 85 Whistle Back, Part 1 (score, written 2026-12-27 00:29 UTC run; for the first free slot after Blast Off, ~08:29 UTC Dec 27, unless the Still On? P8 vote shows first -> P9 finale)

Fresh Part 1 in the top-3 shape (parent VISIBLE and busy, touch from behind, while MOVING). Grandpa's private ritual: every Sunday
he drives us home across the back field on his tractor, me in the hay wagon behind, and he whistles the same song the whole way so
I know he's there. Tonight it gets cold and he pulls his scarf up over his mouth (I watch him do it)... and the whistling doesn't
stop: it comes from the hay behind me. Then the hay leans on my back and a grey hand rests on my shoulder. Grandpa looks back and
waves; he thinks it was me.
NEW location: hay wagon behind a tractor in a snowy field at night (new scene `haywagon`). NEW monster: the thing in the hay
(grey hand over my shoulder). NEW twist: the proof the ritual is fake is VISIBLE (the scarf over his mouth) while the ritual sound goes on.

Hook (hookscore only-knows 80.0 STRONG; alts 78.6 "...The hay behind you just whistled it.", dont-other 73.6; hookvariety
only-knows run of 2 after Blast Off = soft cap, OK): "Only your grandpa whistles that song. Something behind you just did."
Card: HIS MOUTH IS COVERED. (card_y 345, in the sky above his scarfed face). Vote JUMP OFF / WHISTLE BACK.
Voice DRY: 8 lines, 65 words, est 35.6 s incl. end card, nothing guessed or spelled out. Setup lint fixed (19 -> 16 words).
hookframe r1: card 0.31 / below 0.67 / loop 0.083 OK.

## Six cues
- LIGHT: ONE motivated source = the oil lantern hung on the tractor's rear left fender (warm, swaying on HW_BUMP); it rims
  Grandpa's coat and his turned face, spills on the hay and the grey knuckles. Everything else is blue snow-light; the barn window on
  the horizon is a tiny warm point (home).
- TEXTURE: plaid coat, knit scarf ribs, tyre lugs, wooden rail planks, loose hay straws, snow grain, film grain.
- DEPTH: foreground = my shoulder + mittens on the front rail + hay; middle = tractor + Grandpa (drawn full size, scaled 0.7 with
  XDraw); background = fence posts streaming toward camera, tree line, barn; fog between.
- MOTION: forward roll: fence posts + wire swell toward camera and exit; tyre lugs turn; field bumps (HW_BUMP 0.9 s) bob the
  tractor 0.6x and the wagon 1x (parallax); lantern swings late (overlap); scarf eases up; wave swings; grey hand slides in over the
  shoulder and squeezes on HW_SQ.
- EFFECTS: falling snow, breath (fogs through the scarf, streams when whistling), straws lifting in the lantern light (hay),
  red grade on the ask, flash + shake on the lean.
- SOUND (DONE 01:29 Dec 27): new `haywagon` bed (slow diesel putter under 200 Hz, wagon creak on HW_BUMP, wheel crunch on snow, low wind) +
  new sfx `grandpa_tune` (whistled original 6-note phrase with the high note slightly flat = "the part he always messes up"); the
  whistle in shot 5 comes from BEHIND (quieter, drier, darker LP) than shot 3's. Sting on the flash, hush before "Then...".

## Shots
1. HOOK: Grandpa looking back, scarf over his mouth; grey hand on my shoulder bottom-left. Card in the sky.
2. "Every Sunday, Grandpa drives us home." wide, field streaming.
3. "He whistles the whole way... so I know he's there." close on Grandpa turned, lips puckered (warm memory).
4. "Tonight it got cold. He pulled his scarf over his mouth." close, scarf rises.
5. "The whistling... didn't stop." mid, straws lift; whistle sfx from behind.
6. "Then... the hay behind me leaned on my back." FLASH + shake + sting, grey hand slides in (peak ~60%).
7. "Grandpa waved. He thinks it was me." wide, wave + hand.
8. "Do I jump off... or whistle back?" = hook framing (loop). hold 0.4.

Caption: captions/85-whistle-back-part1.txt (detect 78.4 PASS / caption.py READY).
First comment (fccheck 83.8 PASS): "Grandpa's scarf is still up over his mouth and he hasn't turned back around. Weird part? We passed the second fence at 7:46 and the whistling skipped the high note, the exact way Grandpa always does. Jump off or whistle back? Drop one word. Part 2 goes with whatever wins."
YouTube title: "Only Grandpa whistles that song. Something behind you just did #shorts"

## TODO before render (render once the backlog drops under 2, i.e. after Treehouse Bell P2 posts at 02:29)
- DONE 01:29: `haywagon` bed + `grandpa_tune` (shot 3) / `grandpa_tune_back` (shot 5) sfx built, SCENE_AMB wired; test mix 12 s: tune -22 dB RMS / phone -26, back -23 / -28, bed -25, clip 0, spectrogram clean (nothing above ~5 kHz after the rustle band fix).
- DONE 01:29: shot 3 face dimmer fill + softer lantern glow + breath puff moved below/left of the mouth (stills-r5.jpg). Shot 4 reframed closer (cam 1.8/1.9) after the same-camera lint.
- DONE 02:29: tyre lugs lifted (52,50,60 w15) + rim catch-light on the lantern side; card_y 345 -> 365 (tag no longer clipped).
- DONE 02:29 (rendered, sheet OK): animate-check the forward stream (posts must swell toward camera, eased with the bumps) on a 3 s test clip.
directed: yes (score)
