# 112 Grapes, Part 1 (score, 2026-12-31 06:29 UTC run)

Story: every New Year's Eve Dad lays out twelve green grapes in a ring on my plate, one per midnight chime, and counts them off with
the TV. Tonight he's standing by the TV in a paper party hat, back to me, finger up. The ceiling light goes out; a thirteenth, peeled
grape drops into the middle of the ring from the empty chair on my right; a long grey hand. Dad keeps counting. Now it holds the grape
to my mouth. Vote EAT IT / DROP IT. Shape: HOLD STANDOUT (trusted adult visible + busy, copy SEEN beside me, it joins our ritual).
Trend premise: "12 grapes at midnight" (trends.md since 12-27). Slot: Jan 1 ~05:29 UTC (Grapes slot in plan) or the first free slot
after First Foot; render when the backlog has room.

## Six cues
- LIGHT: once the ceiling light is off, ONE source = the TV; its colour follows the fireworks on its screen through a smooth burst
  envelope (gold / red / blue / green / pink, 1.3 s), rim on Dad's head and sweater edge, spill across the tablecloth, rim on the knuckles.
- TEXTURE: red damask wallpaper, lace lines in the tablecloth, glossy grapes with highlights, the peeled grape pale and glassy, grain.
- DEPTH: FG my red-sweater hands; MG plate + ring of 12 + the grey hand from the right; BG Dad, TV, cabinet, dark window; haze.
- MOTION: grey arm slides in with a damped overshoot; dropt = the 13th falls (ease-in) and lands at 0.40 s with one small bounce at
  0.55 s; offer eases it up toward the camera (hand scales 2.0 -> 2.5); Dad's counting finger bobs on a 1.1 s clock.
- EFFECTS: fireworks on the TV and far in the window, snow past the window, dust in the TV light.
- SOUND: amb house; sfx midnight_chime (deep TV-speaker bong on Dad's 1.1 s clock), click (light), grape_drop (soft wet tick + tiny
  china ring + 200 Hz thump at 0.40 / 0.55 s), sting on the flash; auto hush.

## Shots (9)
0 hook 1.32x: grey fingers pinching the glowing peeled grape over the ring of 12, Dad at the TV; card DAD GAVE 12. WHO GAVE 13? (card_y 1450)
1 warm wide: "Every New Year's, Dad lays out twelve grapes."
2 dad view, warm: "One per chime, with the TV." (midnight_chime)
3 wide, light off: "The light went out." (click)
4 flash 1.35-1.5x: "Then... a thirteenth grape dropped in." (grape_drop, sting, shake)
5 close: "From the empty chair beside me."
6 dad view: "Dad keeps counting." (midnight_chime)
7 wide: "Now it's holding it to my mouth." (offer)
8 vote, hook framing, red: "Eat it... or drop it?"

Hooks (hookscore): 94.8 "Don't eat the thirteenth grape. Dad only gave me twelve." (USED, dont-other) | 85.8 never-rule "Never eat a
grape Dad didn't count." | 84.4 | 80.8 only-X | 53.4.
Voice DRY: 9 lines, 55 words, est 32.3 s; setup trimmed to 18 words (LINT 22 -> ok), est 34.0 -> 32.3 s.
Stills r1 checked: hookframe OK (card 0.38 / below 0.65 / loop 0.087). r0 fixes before stills: grey hand 1.6 -> 2.0x (small in the wide),
grape held again during offer (r0 offer showed an empty hand), TV moved up (bezel overlapped the cabinet). The fingertip nail sits on the
peeled grape and reads like a pupil: an eyeball-grape, kept on purpose. Open for r2: Dad's sweater is a tall flat box (add sleeve gap,
hem band like puzzle's Grandpa), hook cam cy 0.68 cuts his party hat (try 0.62), sound.report on a test mix of the two new sfx.
Caption captions/112-grapes-part1.txt: detect 75.9 PASS / caption.py READY.
First comment: "Dad just said six without turning around. The grey hand is still holding the grape an inch from my lips, and it smells like the grapes in Dad's bowl. Eat it or drop it? Drop one word. Part 2 goes with whatever wins." (detect 78.9 PASS)
YouTube title: "Don't eat the thirteenth grape. Dad only gave me twelve. #shorts" (64 chars)
directed: yes (prep; render + check_animation + sound.report + spectrogram at the render run)

## r2 (2026-12-31 07:29 run)
- Dad: shaped torso (sloped shoulders, waist taper), ribbed hem band, back seam + 2 folds pulled by the raised arm, cuff on the counting arm;
  right arm now hangs down the shadow side with a hand under his grape bowl (r1 bowl floated by his hip); sweater stops at the table edge.
- Hook + vote cam cy 0.68 -> 0.5 so Dad's head, party hat and counting finger are in frame 1; card moved 1450 -> 1060 (over his lower
  sweater, above the grape). Tried 1450/1700/1740/1560/1600: those hid the grape or fell off the bottom under the IG caption UI.
  hookframe OK card 0.13 / below 0.31 / loop 0.080; frame 1 shows Dad + card + grey hand with the peeled 13th + the ring of 12.
- Shot 7 line "Now it's holding it to my mouth." -> "Now it holds it to my lips." (tighter; "the grape" version tripped the 3x-repeat LINT).
  Voice DRY: 9 lines, 55 words, est 32.3 s, no GUESSED words, no LINT.
- sound.report test mix (house amb): midnight_chime -7.0 pk / -21.7 RMS / phone -25.9 ok; grape_drop -11.1 / -22.3 ok, china ring lands at
  +0.40 s (2.9 + 4.4 kHz partials) = the picture's drop clock; click HOT -1.6 (shared click, same as earlier Reels). No hiss block.
