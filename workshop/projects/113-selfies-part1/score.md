# 113 Selfies, Part 1 (score, 2026-12-31 09:29 UTC run)

Story: since I was seven, Mom and I take the SAME flash selfie on the couch on the 1st of every month. NYE, Mom asleep at the other end
of the couch, I line up all twelve for my 2026 photo dump: a grey figure with flash eyeshine is in every one, closer each month (window
-> doorway -> room -> behind the couch -> hand on Mom's shoulder in December). Then the phone flashes by itself and saves a 13th: Mom
asleep, me scared, a grey face against my cheek smiling Mom's smile. Real grey fingers curl onto my thumb on the vote. Vote POST IT /
DELETE IT. Shape: private family ritual + trusted adult asleep beside me (dont-asleep-but) + impossibility visible in frame 1.
Trend premise: year-end photo dumps / "last photo of the year" posts on Dec 31 (trends.md 12-28, 12-31). Slot: Dec 31 14:29 UTC
(9:29 AM ET NYE) or the first free slot; render once Grapes posts at 11:29 (backlog then = First Foot + Selfies).

## Six cues
- LIGHT: ONE source = the phone screen; the room glow and the hand rims take the screen's mean colour (warm photos -> warm spill,
  the dark 13th -> cold); inside each photo the light is the phone's flash (faces bright, room falling off, eyeshine on the figure).
- TEXTURE: film grain (film2), scanline-dim wall in the photos, couch fabric band, flash catchlights.
- DEPTH: FG my dark hands + phone; MG the photo (faces in front of the couch back); BG window / doorway in the photo; room view:
  armrest + Mom FG-MG, window with far fireworks BG.
- MOTION: swipes hold ~30% then ease out with a small settle; the grey fingers curl in with a damped overshoot; Mom's blanket
  rises with her breathing; phone sways in my hands.
- EFFECTS: dust in the screen light, NYE fireworks far in the window (room view), the shutter flash pop at 0.12 s.
- SOUND: amb house; whoosh on the swipe run; sting on December (flash shot, auto hush before it); shutter on the 13th.

## Shots (10)
0 hook 1.32x grid: all twelve thumbnails with the figure + eyeshine; card IT'S IN ALL 12 SELFIES (card_y 250)
1 Jan photo: "Every month, Mom and I take the same selfie."
2 grid: "Tonight, my photo dump."
3 Jan, push into the window: "January... something's at the window."
4 swipe Jan -> Jun: "June... the doorway." (whoosh)
5 flash Nov -> Dec: "December... its hand is on Mom's shoulder." (sting, shake)  <- peak at ~55%
6 room: "Mom's asleep beside me."
7 13th fades in with the shutter pop: "Then my phone took a thirteenth." (shutter)
8 13th close: "Its face is against mine."
9 vote, red, grey fingers onto my thumb: "Post it... or delete it?" (loops to the phone/grid)

Hooks (hookscore): 92.6 "Don't post our selfies. Mom's asleep, but it's in all twelve." (USED, dont-asleep-but) | 84.4 only "Only Mom
and I are in our monthly selfie. Not this year." | 81.8 dont-other | 80.2 never | 46.2.
Voice DRY: 10 lines, 59 words, est ~33.7 s, selfie(s) added to voice.py EXTRA (was GUESSED, correct sˈɛlfiz).
Stills r1: projects/113-selfies-part1/stills-sheet.jpg; hookframe OK card 0.15 / below 0.85 / loop 0.163. r1 fixes: December figure's
head moved over Mom's head + arm rerouted from behind her head onto her near shoulder (r0 hid the head behind her hair and the arm read
as a pole), figure clipped below the couch back (r0 showed grey legs under the sweaters), card 520 -> 250 so all 12 thumbs show.
Open for r2: faces are clean flat shapes (add a soft shadow side + hair strands), room view couch reads like a bed (add cushion seams),
test-mix whoosh/shutter levels with sound.report.
Caption captions/113-selfies-part1.txt: detect 92.8 PASS / caption.py READY.
First comment: "It's 11:58 and Mom just shifted on the couch and mumbled one more for the year. Her eyes are still closed. I've got photo 13 open on my screen and I can still feel its cheek, cold, right against mine. Post it or delete it? Drop one word. Part 2 goes with whatever wins." (detect 97.9 PASS)
YouTube title: "Don't post our selfies. Mom's asleep, but it's in all twelve #shorts" (68 chars)
directed: yes (prep; render + check_animation + sound.report + spectrogram at the render run)

## r2 (2026-12-31 10:29 UTC run)
- Faces: shadow-side skin crescent (flash from camera-left), soft jaw shade, cheeks, Mom's hair strands from the parting + side locks, my hair highlight arcs.
- Room view: now a SOFA (frame back, 3 back cushions with lit tops, seat seams, piped front edge, rolled arm, throw pillow under Mom's head), Mom's shoulder under the blanket, soft folds + hem (r1 = two flat slabs read as a bed).
- Voice trimmed 59 -> 55 words / est 32.3 s, setup 18 words: "Every month, the same selfie with Mom." / "Tonight's photo dump." / "Its cheek touches mine." DRY clean, no LINT, no GUESSED.
- Stills r2 + hookframe OK 0.16 / 0.84 / 0.162.

## render (2026-12-31 11:29 run)
- Rendered 32.1 s, 11.9 MB (prepost --fix PASS). check_animation: nothing broken, 16 shots avg 2.00 s (longest 4.63), -15.4 LUFS / peak -0.6. sound.report clipping 0, hush -29 dB at 14.6 s before the sting, HOT only on whoosh/sting/shutter hits, no QUIET / PHONE-INAUDIBLE; spectrogram speech-shaped, no hiss block.
- r1 render: the phone header "2026 photo dump / 12 selected" sat behind the hook card and its glyphs poked out between IT'S IN ALL / 12 SELFIES in frame 1 -> scene param hdr=0 on the hook shot, re-rendered; frame 1 now clean (card + 12-photo grid with eyeshine + Post button).
- directed: yes. Sheet render-sheet.jpg.
