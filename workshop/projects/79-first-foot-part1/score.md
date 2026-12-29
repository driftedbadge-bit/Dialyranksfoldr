# 79 First Foot, Part 1 (score, written 2026-12-25 22:29 UTC run) - the New Year's Eve story

Plan item "New Year's Eve story (build Dec 27-29, post Dec 31)". Winning shape: a private family ritual (Dad's Scottish "first foot":
out the door at 11:59 with a lump of coal, three slow knocks at midnight, first one in brings the year's luck) that something else
knows; ordinary home at night; the trusted person is VISIBLE elsewhere in frame 1 (Dad's silhouette in the front-door glass, coal up)
while the ritual knock comes from the cellar door behind you. NEW location (front hall at midnight, fireworks), NEW monster (something
in the cellar that brings its own coal), NEW twist (whoever's first in stays all year). Not "asleep", no text-message proof.
Post slot: Dec 31 evening US (00:00-05:00 UTC Jan 1 is too late; aim for the Dec 31 ~17:29-23:29 UTC runs). Render Dec 29-30.

Hook (hookscore 87.0 STRONG; alts 84.4 "Don't open it. Dad's holding the coal, but someone's knocking." / 84.2 / 81.6 timestamp
"12:00. Dad's beside you, but his midnight knock is at the door."): "Don't open it. Dad's out front, but the knock's behind you."
(hookvariety: dont-other, run of 2 = OK.)  Card: DAD'S OUT FRONT. WHO'S KNOCKING?  (card_y 1150: hookframe card 0.07 / below 0.55 / loop 0.048 OK)
Vote: LET IT IN / KEEP IT SHUT.  68 words, est 36.6 s incl. 3 s end card (<=33 s narration+card bucket target ~ hit).

## Six cues
- LIGHT: one source = the fireworks through the front door's frosted half-glass, colour-cycling (6 hues, ~1.1 s burst clock), pulsing
  a pool down the hall boards and a faint wash on the cellar door. Everything else near-black.
- TEXTURE: frosted-glass blur on the outside view, floorboard lines, grain from film2.
- DEPTH: FG blurred newel post + banister (left), MID the cellar door side-on (right), BG the front door + Dad's silhouette + bursts.
- MOTION: Dad sways slightly; his watch arm rises on an ease; cellar door jolts on the FF_KNOCK clock (0.30/1.00/1.70 s of 2.6 s);
  fingers slide out of the gap and curl down at the knuckles; the coal slides out onto the boards.
- EFFECTS: firework bursts (12-spark rings that droop), snow in the glass, dust shaken out of the gap on each knock, hall haze.
- SOUND: amb `nyehall` = still house air + muffled firework booms on the picture's burst clock (+ harmonics for phones) + small crackle
  clusters + a far cheer swell; sfx `slowknock3` = CC0 plank impact -3 st + 90 Hz body on the knock clock; sting on the flash; hush auto.

## Shots (stories.py FIRSTFOOT, scene `firstfoot`)
1. HOOK (cam 1.32): Dad in the glass with coal + cellar door knocking + fingers 0.55 out of the gap. Card in the empty middle band.
2. "At eleven fifty-nine, Dad steps out with coal." (wide, Dad fades into the glass)
3. "Midnight: three slow knocks. First one in brings luck." (mid, glass + door)
4. "Fireworks started. Dad was still checking his watch." (push on the glass, watch arm up)
5. "Then three slow knocks... from the cellar door." FLASH + shake, knocks on the cellar door (peak ~55%).
6. "Grey fingers slid coal under it." (low on the gap: fingers + coal slide out)
7. Dad (voice dad): "Don't open it. Whoever's first in... stays all year." (red grade, on the glass)
8. "Do I let it in... or keep it shut?" = hook framing (loop), hold 0.4.

## Prep done (22:29 run)
- Scene `firstfoot` (noir.py), amb `nyehall` + sfx `slowknock3` (sound.py), SCENE_AMB firstfoot->nyehall (film2.py), story dict FIRSTFOOT.
- Voice dry-run: 8 lines, 68 words, est 36.6 s; only guess "fireworks" -> fˈIəɹwˌɜɹks (fire+works, fine).
- Stills round 1: fingers curled UP (bend sign) -> fixed; Dad's coal moved up by his shoulder so it reads against the sky; hook card
  moved from 330 (covered Dad, card 0.47 WARN) to 1150.
- Caption captions/79-first-foot-part1.txt: detect 83.4 PASS / caption.py READY.
- First-comment draft (fccheck 81.8 PASS): "Dad's still frozen at the glass, coal up by his shoulder. Weird part? Nobody's been in that cellar since the pipes burst in November, and at 12:00 sharp it knocked three times, slow, exactly like Dad does. Let it in or keep it shut? Drop one word. Part 2 goes with whatever wins."
- YouTube title draft: "Don't open the door. Dad's away, but he just knocked #shorts" (12-28 02:29 trim to <=33 s, dont-away hook 85.8)
- Next: stills round 2 at phone size (overall brightness; the coal in Dad's hand is small), AUDIO check after first render.
- 12-26 19:29 stills round 3: shot 6 cy could not fix the edge (cam clamps at the canvas bottom, 1.6x => max cy ~0.69); fingers re-spaced in noir `_ff_fingers` (u 0.14+0.15j), all 4 tips + nails now in frame (stills-r3.jpg).
  Render: `ONLY=79-first-foot PART=1 nohup python3 engine/run.py out &` (Dec 29-30, when backlog < 2).
- 12-27 10:29 setup trim (run.py setup lint said 25 words before the first turn = LEAKY risk): shots 2-4 now "Dad stepped outside with coal." /
  "Midnight: three slow knocks. First in brings luck." / "Fireworks. Dad checked his watch." = 18 words; voice DRY 8 lines / 61 words, est 34.3 s
  (was 36.6 s; now near the <=33 s bucket). Framing unchanged; re-check stills timing at render. First comment still fits.

## 2026-12-29 00:29 run: hook fix
- Old hook "Don't open the door. Dad's away, but he just knocked." contradicted frame 1 (Dad is visible through the glass, and the knock comes from the cellar door, not the front door).
- New hook "Don't open your cellar. Dad's outside, but it knocks like him." hookscore 85.6, formula dont-away (best hold formula); matches the card "DAD'S OUT FRONT. WHO'S KNOCKING?" and shot 5 "Three slow knocks... from the cellar." DRY voice clean (57 words, est 33.0 s). Stills re-made with today's engine: unchanged, hookframe OK (card 0.08 / below 0.56 / loop 0.047).
- YouTube title: "Don't open your cellar. Dad's outside, but it knocks like him #shorts" (68 chars).
