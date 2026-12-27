# 73 Still On?, Part 9 (score; TURN AROUND branch, PREP)
Directed: yes (animation-director, self-approved against review.md, unattended run 2026-12-27 07:29 UTC)

Why now: P8 (posted 2026-12-26 20:31) = 282 v at 11 h, x1.57 FAST HOLDS, hold 58% (best young Reel). Its KNOCK / TURN AROUND vote is
not visible yet (Windsor IG comment cache 21 h old). TURN AROUND prepped (the series audience keeps picking the option that keeps me
with Dad); KNOCK branch = TODO (SLED9_KNOCK: I knock, Grandma's door opens a crack and IT answers in my voice; keep shots 5-9).
Render: `ALT=SLED9 ONLY=73-still-on PART=9 nohup python3 engine/run.py out &` (ALT now ADDS a part that is not in STORIES), or add
SLED9 to STORIES. Post in the first slot after the backlog (Whistle Back 08:29, Hold Your Breath 11:29) unless the vote shows KNOCK.

Story: I turn my back on Grandma's dark door: the REAL Dad stands on the path with my sleeping sister, both mittens under her knees
(so who did "Dad" carry in?). Dad: "Get on. That isn't Grandma's house anymore." I sit; he taps my boot twice (the real ritual).
FLASH (~55%): two more taps from behind, the face rising beside me is mine (mimic). It whispers "Still on?" in my voice. Dad stares
over my head. Vote ANSWER IT / KICK IT, footer THE WINNER DECIDES THE ENDING (Part 10 = finale). Last shot = hook framing (loop).
Hook dont-other 85.8 STRONG "Don't knock. Dad never went inside, so who did he carry in?" (alts 81.4 "Don't knock. Dad's right
behind you, so who did he carry in?"; 76.6 only-knows; 52.2). hookvariety dont-other run of 1 OK. Card "DAD NEVER WENT INSIDE."
card_y 1480; hookframe card 0.20 / below 0.63 / loop 0.110 OK.

## Six cues
- LIGHT: the sled lantern only (porch=0: we face away from the dark cabin now).
- TEXTURE: film2 grain, sled wood, knit hat ribbing on the mimic face.
- DEPTH: FG the mimic face rising at left; MG sled + boots; BG Dad + sister on the path, pines, the far home window.
- MOTION: Dad's head turns (dturn 0 -> 1, eased), red mitten taps on the SL_TAP grid, face slides up (rise 0.3 -> 1) on the flash.
- EFFECTS: falling snow (two layers), fog, lantern-lit flakes.
- SOUND: amb snowpath (Dad's crunch stops: stop=1), boot_tapt on every tap, hush + sting on the flash, mimic voice dry and close.

## Shots
0 hook (Dad turned + sister + mimic face, zoom 1.3) | 1 two taps, I turned around (wide) | 2 Dad right there, sister asleep |
3 Dad: get on (dturn 0->1) | 4 he tapped my boot twice, still on? (mtap) | 5 FLASH: two more taps from behind (rise + mimic) |
6 mimic: "Still on?" | 7 Dad stared over my head (cam moved to 0.36 so the mimic face + Dad's up-look share the frame) | 8 vote, hook framing.
Stills r1: all read at phone size; r1b shot 7 reframed. Voice DRY: 9 lines, 71 words, est 37.7 s incl. end card, nothing spelled out.
Caption captions/73-still-on-part9.txt (detect 76.1 PASS / caption.py READY).
YouTube title "Don't knock. Dad never went inside, so who did he carry in? #shorts"
First comment draft (fccheck 94.5 PASS): "Real Dad's still got both red mittens under my sister's knees, and it's 10:31. Weird part? The kid on the sled with my blue hat taps my boot twice every 40 seconds, like it's counting Dad's steps for him. Answer it or kick it? Drop one word. The ending goes with whatever wins."
animcheck shots 3 + 5 OK (swing 3% / 23%, max step <0.002: dturn eases, the mimic face slides in smoothly). READY TO RENDER (TURN AROUND).

## KNOCK branch (SLED9_KNOCK, prepped 2026-12-27 09:29 run; render only if the P8 vote comes in KNOCK)
Directed: yes (self-approved against review.md, unattended). Render: `ALT=SLED9_KNOCK ONLY=73-still-on PART=9 nohup python3 engine/run.py out &`,
then copy captions/73-still-on-part9-knock.txt over captions/73-still-on-part9.txt and commit caption + video together.
Story: I knock two, then two (Grandma's knock); the porch bulb comes back on; small footsteps; the door opens on ME: my blue hat, my
face, a smile too wide, pinprick pupils, and grey fingers far too long curled round the door frame (not its hands). It says "Who's
there?" in my voice; Grandma calls from inside "Sweetheart? Who's at the door?"; it holds the door open for me. Vote SHOUT / GO INSIDE.
Hook dont-other 87.0 "Don't knock. You're outside, but you just opened her door." (alts 85.6 x2, 84.4 only-knows, 80.0, 38.4).
Card "YOU JUST OPENED HER DOOR." card_y 1480; hookframe card 0.05 / below 0.74 / loop 0.106 OK (knock-hookframe.jpg).
Six cues: LIGHT porch bulb + hall spill behind the figure (rim light on its hat); TEXTURE film2 grain, log wall; DEPTH sled FG, porch
MG, warm hall BG; MOTION door eases open, porch light fades up, head tilts + smile widens (dsmile) on the flash; EFFECTS snow, roof
snow shaken loose on each knock; SOUND door_knock22 (CC0 wood, two then two on SL_KNOCK), hush + sting on the flash, mimic + grandma voices.
Shots: 0 hook (zoom 2.6 on the doorway) | 1 knock (door shut, dark) | 2 porch light on | 3 footsteps, door opens | 4 FLASH my hat, my
face, my smile | 5 mimic "Who's there?" | 6 grandma "Sweetheart? Who's at the door?" | 7 smiled wider, held the door | 8 vote = hook framing.
Voice DRY 9 lines / 66 words / est 36.0 s, nothing spelled out ("footsteps" guessed fˈʊtstˌɛps = correct).
Stills r1 figure read as a cute peg doll -> r2 shoulders, arm + blue mitten, wide eyes / pinprick pupils, cheek-to-cheek smile, head
tilt -> r3 fingers thicker, curled OUT over the right frame onto the logs. animcheck shots 1/3/4 OK (no strobe; door + smile ease).
Sound test door_knock22: peak -5.1 / RMS -18.0 dBFS, clean spectrogram (nothing above ~4 kHz).
Caption captions/73-still-on-part9-knock.txt (detect 81.6 PASS, caption.py READY).
YouTube title "Don't knock. You're outside, but you just opened her door #shorts"
First comment draft (fccheck 80.0 PASS): "It's still holding the door, and it hasn't blinked since 10:27. Weird part? Grandma just called my name again from the kitchen, but the grey fingers on the frame moved closer to its own shoulder. Shout or go inside? Drop one word. The ending goes with whatever wins."
