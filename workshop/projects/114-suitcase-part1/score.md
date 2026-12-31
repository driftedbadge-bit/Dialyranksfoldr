# 114 Suitcase, Part 1 (score, 2026-12-31 12:29 UTC run)

Story: every NYE since I was five, Dad and I do the suitcase lap: roll EMPTY suitcases once round the block at 11:55 so the new year
takes us somewhere. Dad runs ahead and waits at the corner under the streetlight, waving me on. Halfway, my little red spinner gets
heavy; something knocks from inside; the zipper opens by itself (eyeshine in the gap); a long grey hand slides out, down the handle,
onto my mitten. Dad's still waving. Vote LET GO / KEEP RUNNING. Shape: private family ritual + trusted adult visible but far
(dont-away hook) + the impossibility visible in frame 1 (grey hand out of the zipper gap). Seasonal premise: trends.md 12-27
(upworthy NYE traditions, "empty-suitcase lap round the block"). Slot: Dec 31 ~17:29 UTC (render at 14:29 after Selfies posts).

## Six cues
- LIGHT: ONE source = the sodium streetlight at the corner AHEAD: back-light, orange rim on the suitcase's far edge, on Dad's
  silhouette and on the grey hand; shadows run toward me. Far NYE fireworks tint the sky every 3.3 s (not a key light).
- TEXTURE: film grain, snow-surface noise, moulded ridges on the shell, sidewalk joints.
- DEPTH: FG my mitten + telescoping handle; MG the suitcase; BG the walk receding to Dad + corner + houses; snow haze.
- MOTION: joints flow toward me while rolling (perspective-correct), wheel judder, eased slow-down + tilt when it gets heavy, lid
  bump on the knock clock (0.30 / 0.62 s), zipper slider travel, hand slide with a damped settle on my mitten, Dad's wave cycle.
- EFFECTS: snow (+ flakes lit in the lamp cone), breath puffs, far fireworks, eyeshine in the gap.
- SOUND: new amb `suitcaselap` on the rolling shots (wheel rumble + double clack per joint + CC0 snow footsteps + far fireworks),
  `nyeyard` once stopped; knock on shot 4, zip + sting on the flash shot (auto hush before it).

## Shots (9)
0 hook 1.4x wide: grey hand out of the open zipper on the red suitcase, Dad waving at the corner; card MY EMPTY SUITCASE KNOCKED (card_y 250)
1 warm memory, rolling: "Every New Year's Eve, Dad and I roll empty suitcases round the block."
2 dad view: "Tonight Dad ran ahead."
3 slowing + tilt: "Halfway... mine got heavy."
4 tight 1.6x, knock + shake: "It knocked. From inside."
5 close on the lid gap, flash + zip + sting: "The zipper opened... by itself."  <- peak ~58%
6 hand slides down the handle onto my mitten: "A grey hand slid onto mine."
7 dad view: "Dad's waving me on."
8 vote, red, fingers lengthen (loops to the hook framing): "Let go... or keep running?"

Hooks (hookscore): 84.4 "Don't run the lap. Dad's ahead, but my empty suitcase is knocking." (USED, dont-away) | 84.4 "Don't roll it..." |
84.4 "Don't let go..." (opener used twice recently) | 79.4 only | 49.8.
Voice DRY: 9 lines, 57 words, est 33.0 s, no LINT; suitcases pinned in voice.py EXTRA (GUESSED form sˈutkˌAsɪz was right).
Stills r1 -> r2: r1 fingers were tiny at the gap (unreadable in frame 1), suitcase a flat red box, arm a thin pole with a claw,
close view too tight to see the gap. r2: bigger solid hand (back-of-hand + knuckle shade + 4 long fingers + thumb), thick forearm,
lid gap 56 px with eyeshine, far third of the lid lit, carry handle, mitten with thumb + cuff + sleeve, dim lit windows so the
houses read, grey darkened (r2 glowed bone-white). hookframe OK 0.16 / 0.84 / loop 0.10.
Open for render: check the hand slide speed on shot 6; check the joint-clack level vs voice with sound.report.
Caption captions/114-suitcase-part1.txt: detect 85.6 PASS / caption.py READY.
First comment: "It's 11:58. Dad just yelled come on, kiddo, we'll miss it, and now he's walking back up the block toward me. The grey hand hasn't moved off my mitten, and the lid keeps lifting a little, like it's breathing. Let go or keep running? Drop one word. Part 2 goes with whatever wins." (detect 93.5 PASS)
YouTube title: "Don't run the lap. Dad's ahead, but my suitcase is knocking #shorts" (66 chars)
directed: yes (prep; render + check_animation + sound.report + spectrogram at the render run)

## r3 (2026-12-31 13:29 UTC run)
Grey arm r2 was one straight, evenly lit strip (read as a flat ribbon at phone size). r3: two tapered segments with a bony elbow knob
that lifts off the lid toward the left, three tendon lines on the forearm, a soft cast shadow on the red shell toward me (streetlight
behind it), rim light on the upper arm only. Dad's waving arm: shoulder -> elbow -> forearm + mitten with thumb (r2 = one stick + ball).
hookframe OK 0.16 / 0.84 / loop 0.10. Still render at 14:29 after Selfies posts.

## render (2026-12-31 14:29 UTC run)
- DRY voice clean (9 lines, 57 words). Rendered 31.1 s; prepost --fix PASS, 11.5 MB. check_animation: nothing broken, 17 shots avg 1.83 s (longest 4.67), -15.2 LUFS / peak -0.6. Sheet render-sheet.jpg: card MY EMPTY SUITCASE KNOCKED over the suitcase with the grey hand in frame 1; Dad waving at the corner; knock / zipper / hand on handle; ends on LET GO / KEEP RUNNING.
- r1 spectrogram: a 1.4 s bright block to 12 kHz at 17-18.4 s (zip teeth through one order-2 lowpass + the sting's blue-noise crack). Fixed in sound.py (order-4 lowpass on zip, sting crack band-limited to 6 kHz), AUDIO_ONLY re-mix: block now fades above ~7 kHz, clipping 0, hush -21.8, HOT only on the hit.
- directed: yes.
