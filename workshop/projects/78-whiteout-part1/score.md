# 78 Whiteout, Part 1 (score, written 2026-12-25 15:29 UTC run)

The Still On? spin-off the WHAT'S WORKING rule asks for the day after a 2x post (Still On? P1 1,501 v, P2 1,263 v, P3 358 v at 4 h x2.31).
Same SHAPE (a parent walking you home through snow at night with a two-touch check-in ritual; both of the parent's hands visibly
busy; the ritual touch arrives anyway), but a NEW location (open blizzard field on the walk up from a drifted-shut road, snow fence,
farmhouse window far off), a NEW monster (something at the end of a second rope in the whiteout behind you) and a NEW twist
(Mom only brought one rope). No sled, no sister, no grey face on a rail.

Hook (hookscore 88.0 STRONG, alts 78.7 timestamp / 67.9 / 46.8): "Don't tug back. Mom's hands are full, but your rope just tugged twice."
Card (max 6 words): MOM'S HANDS ARE FULL. WHO TUGGED?
Vote: UNTIE IT / TUG BACK.  Length target ~32 s + 3 s end card (<=33 s Reels: 333 v / 40% hold vs 168 / 33%).

## Six cues
- LIGHT: one warm source = Mom's oil lantern swinging in her right hand ahead of us; everything else blue-grey whiteout; the farmhouse
  window is a tiny second warm dot far up the hill (the goal, never a light source on us).
- TEXTURE: grain + wind-streaked snow on the lens; rope fibres catch the lantern light.
- DEPTH: foreground = my two mittens on the rope + the rope at my belt; middle = Mom from behind (baby bundle on her chest, lantern);
  background = snow-fence posts fading into white haze, farmhouse dot. Parallax on the fence posts.
- MOTION: Mom's lantern swings on a pendulum ease; the forward rope sags and lifts with her steps; the BACK rope snaps taut with
  anticipation (slack -> tiny pull -> hard tug x2, overshoot, settle).
- EFFECTS: horizontal blizzard snow in two layers (fast near, slow far), ground drift streaming left, breath fog.
- SOUND: wind room tone (CC0 wind from sfx_cc0), boots crunching on Mom's steps, two rope-creak tugs landing on the tug frames,
  hush before the flash, sting on the grey shape.

## Shots
1. HOOK (cam 1.3+): my belt in the foreground with TWO ropes: one forward to Mom's lantern, one going BACK into the white, pulled taut
   (the impossible thing, big). Two tugs. Card band clear of both ropes.
2. "When the road drifts shut, Mom ropes me to her belt for the walk up." (wide: Mom ahead, lantern, fence posts, house dot)
3. "Every twenty steps, she tugs twice. Still there? I tug back." (rope close-up, two tugs forward, my two tugs back)
4. "Tonight she's carrying the lantern and my baby brother. Both hands." (Mom from behind, lantern R hand, bundle L arm)
5. "Two tugs... from behind me." FLASH + shake: the back rope snaps taut; far down it, a tall grey shape in the white, leaning.
6. Mom, whisper, not turning (voice "mom"): "Don't tug back. I only brought one rope."
7. "Do I untie it... or tug back?" = hook frame (loop), red grade, hold 0.4.

## Build notes (next runs)
- NEW scene `whiteout` in noir.py (params: tugf forward tug, tugb back tug, rope2 0..1 second rope visible, shape 0..1 grey figure,
  swing lantern pendulum, bundle). Do not reuse sledpath art.
- Sound: `rope_tug` = CC0 cloth/rope creak + mitten squeeze; SCENE_AMB whiteout = wind (check sfx_cc0/SOURCES.md).
- Voice dry-run lines to watch: "tugs", "tug back", "drifts" (plural -s), "untie".
- Post slot: Dec 26 (first free slot after Still On? P4 and Last Stall). Caption line 1: "Comment one word: UNTIE IT or TUG BACK. Part 2 follows the winner."

## Built (2026-12-25 16:29 run)
- Scene `whiteout` in noir.py (side view, ~0.15-0.3 s/frame): params walk, tugf, mytug, rope2, tautb, tugb, shape, lean, whisper, lamp.
  Tugs on WO_TUG 2.2 s clock (0.25 / 0.60 s shot-local); sfx `rope_tug2` uses the same clock. Amb `whiteout` (gusty wind <1.8 kHz,
  snow grains, coat flap, CC0 snow footsteps 0.55 s). Story dict WHITEOUT in stories.py (8 shots, 70 words, est 37.3 s; voice dry-run OK).
- Flash moved to shot 5 ("Then two tugs... from behind me", shape fades in to 0.45) so the peak lands by ~58%; shot 6 reveals the shape.
- Rewatch detail: rope 2 already lies slack in the snow behind me (rope2 0.6) in shots 2-4.
- Stills: 2 rounds (shape moved further left into the haze + hand lowered so rope 2 reads as a rope; shape darkened to stay readable
  through the haze). hookframe card 0.01 / free 0.87 / loop 0.161 OK. Known nit: the shape's feet read a bit boxy.
- Caption captions/78-whiteout-part1.txt (detect 87.3 PASS / caption.py READY). First-comment draft (fccheck 85.7 PASS):
  "Theo hasn't made a sound inside Mom's coat. Funny thing is, she counted out loud at 11:52 and the rope behind me tugged on the exact same numbers. Untie it or tug back? Drop one word. Part 2 goes with whatever wins."
- Render: `ONLY=78-whiteout PART=1 nohup python3 engine/run.py out &` once backlog < 2.
