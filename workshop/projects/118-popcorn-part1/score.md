# 118 Popcorn, Part 1 (score, 2027-01-01 02:29 UTC run)

Premise: New Year's Day first matinee (posts Jan 1, US holiday afternoon/evening). Top-3 shape: the grey thing DOES Dad's ritual (two
popcorn shakes + "your turn") right behind my ear while Dad is visibly in the lit lobby doorway by the screen, popcorn in one hand and
two sodas in the other. Twist: I'm in the back row; there's nothing behind me but the wall. Vote TAKE A HANDFUL / TURN AROUND.
New location (movie theater), new scene, new sfx, new ambience: differs in location, monster action, twist and look from the week.

## Six cues
- LIGHT: one source = the big screen far ahead (cool blue-white, a new image every 2.4 s, slight flicker). It rims every seat-row top,
  the curtains, the bucket's LEFT edge and the grey fingers. The warm lobby doorway (with EXIT glow) is the only counter-colour and it
  frames Dad. Back view: the projection booth window blazing straight at us.
- TEXTURE: film grain, curtain folds, striped cardboard bucket, acoustic wall panels (back view), knuckle bulges + nail glints.
- DEPTH: screen / far rows with a couple's heads / 9 rows stepping toward us / the row in front / my knees, armrest, soda, Dad's jacket
  at the lens; the bucket + arm big in the right foreground; the projector beam crossing over our heads.
- MOTION: bucket lowers with a small pull-back, overshoot and settle (grey); two shakes = quick dip, up past rest, settle (CN_SHAKE
  0.30 / 0.62 s) with kernels hopping out on arcs; Dad's head turns looking for me and he sways; eyes blink every 3.1 s (back view).
- EFFECTS: dust drifting in the projector beam, the screen's flicker and cuts, step lights glowing.
- SOUND: new ambience "cinema" (room air, booth fan hum, the trailer's muffled rumble swelling on the 2.4 s cut clock + soft low hits,
  lowpass 2 kHz); whoosh on the hook; new sfx "popcorn_shake2" (CC0 soft cardboard bump + ~45 kernel ticks + paper rustle per shake)
  on Dad's shake and on the grey shake; sting on the flash (auto hush before it); cloth on the turn round.

## Shots (7 + end card)
0 hook wide: grey hand holding the bucket over my right shoulder, Dad in the doorway, card DAD'S STILL BY THE DOOR (zoom 1.3-1.4)
1 Dad's plaid sleeve offering our bucket from the seat on my right, two shakes: "New Year's movie. Dad shakes the popcorn twice... your turn."
2 door view (Dad, popcorn + two sodas): "I saved the back row. He's by the door, hands full."
3 FLASH, grey bucket, two shakes: "Then... shake, shake. Behind my ear."
4 hand close: "Your turn... in Dad's voice."
5 back view: booth window, eyes + arm out of the wall's dark, fingers over my seat back: "There's nothing behind me. Just the wall."
6 wide = hook framing (loop), red: "Take a handful... or turn around?"

Hooks (hookscore): 88.0 "Don't take a handful. Dad's by the door, but your popcorn shook twice." (USED, dont-other, hookvariety OK);
85.6 "Only your dad shakes the popcorn twice. He's still by the door." (only-knows); 50.8 "Back row, no seats behind you. So who's passing your popcorn?"
Voice DRY: 7 lines / 58 words / est 33.3 s; all words read correctly, no spelled-out words. Trimmed from 75 words (setup 30 -> 21 words).
Stills r1 (r1 fixes inside the run: rake-on-a-pole hand rebuilt as palm + 4 jointed fingers over the rim + thumb; bucket moved close
to the lens; back-view arm thickened with a hand gripping my seat back). hookframe OK (card 0.19 / below 0.81 / loop 0.112).
Caption: captions/118-popcorn-part1.txt (detect 93.0 PASS, caption.py READY).
First comment: "It's 2:47 and the trailers are still going. Dad's down at door C with two sodas and our popcorn, squinting up at row P like he can't find me. The bucket hasn't moved off my shoulder, and something back there is chewing. Take a handful or turn around? Drop one word. Part 2 goes with whatever wins." (detect PASS)
YouTube title: "Don't take a handful. Dad's by the door, but it shook twice #shorts" (67 chars)
directed: yes

## Render r1 (2027-01-01 02:29 run)
- videos/118-popcorn-part1.mp4: 30.9 s, 11.6 MB (run.py autofix from 24.4 MB). check_animation: nothing broken (23 shots avg 1.34 s,
  longest 4.33, tonal range 241, -15.3 LUFS peak -0.6). sound.report clipping 0, hush 13.48 before the 14.1 sting + shake, HOT only on
  whoosh/sting/cloth hits, no QUIET / PHONE-INAUDIBLE; spectrogram speech-shaped + the shake tick bursts, no hiss block.
  Sheet render-sheet.jpg. Watch item (optional polish): back-view arm is long and thin (reads as a creepy limb, fine at phone size).

## r2 (2027-01-01 03:29 run)
- Dad in the lobby doorway was a flat pictogram (round dot head, box coat, stick legs), and in the door close-up an upscaled 70-px blob.
  Now a backlit human silhouette (head + small ears + neck, sloped breathing shoulders, coat with flared hem, trouser legs, shoes,
  bent arms, lidded sodas with straws, bucket with a kernel heap), door-light wrap on shoulders + head, a soft shadow toward us; the
  door view draws him AFTER the zoom at full resolution.
- Voice trimmed 58 -> 54 words: "Back row. Dad's by the door, hands full." / "Nothing behind me. Just the wall." DRY read all correct.
- Render 29.7 s / 11.0 MB; check_animation nothing broken (22 shots avg 1.35 s, -15.2 LUFS peak -0.5); sound clipping 0, no hiss block.
