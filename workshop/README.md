# Daily Ranks video factory

Short-form "What if" horror stories for YouTube Shorts and Instagram Reels.

- `engine/` - the code that draws and renders each video (Python, Pillow, numpy, ffmpeg)
- `engine/stories.py` - the stories; add a new dict and run `python3 engine/run.py out`
- `videos/` - finished videos (public so they can be posted by link)
- `captions/` - captions checked with the instagram-agent-skill caption linter and humanizer

Every video ends with a two-word choice. Part 2 follows whatever wins in the comments.

## Engine v2 ("noir") - use this for every new Reel (from 2026-12-09)
The user asked for a cleaner, more professional look like the big TikTok/Reels/Shorts horror accounts. v1 (film.py, art.py stick figures) is kept only for old stories.
- `engine/noir.py` - cinematic night scenes made of light: moonlight, light leaking under doors, lamps, fog, bloom, silhouettes with glowing eyes. Scenes: `bedroom`, `hall`, `frontdoor`, `peephole`, `stairs`, `kitchen`, `living`, `snowyard`, `face`, `eye`, `phone`, `monitor` (night-vision baby monitor), `book` (picture book under a lamp), `mirror` (bathroom mirror, reflections act on their own), `driveway` (from your upstairs window: car with headlights, driver door, figure in the beams), `black` (params documented in each function's docstring). Add new scenes in the same style (dark silhouettes + real light sources), never cartoon faces.
- `engine/film2.py` - renderer: punch-in on every cut, handheld drift, shake + chromatic split on scares, grain, vignette, filmic contrast; TikTok-style captions (Montserrat Black, 1-3 words, spoken word pops gold); Anton hook card; red "PART N" pill; clean vote card.
- Story dict: add `style="noir"`; `text` is plain narration (`*word*` = gold highlight, `|` not needed); `say` = the thing speaking; `hook` + `card` on the first shot. Picture should change every 1.5-2 s: use several short shots rather than one long one.

## Stages / countdown template (from Reel 16)
Shot key `stage="N|WORD"` draws a top-left STAGE N badge that pops in and carries over until the next stage; story key `pill="5 STAGES"` replaces the PART pill. Use it for any "5 stages of ...", ranking or countdown Reel. Stairs scene now takes `step` (0 top .. 1 halfway down), `top_light`, `crawl`; pass `fh=270` for a thing on the stairs so the head stays on screen. New sfx: `whistle`, `whistle3`, `whistle_low`.

## Better every run (user, 2026-12-11: "keep on trying, always keep making the videos better and better")
Standing rule for every run that makes a video: score it in quality.md before posting (8 lines, 0-2, compared with the reference video and top creators), ship at least ONE real upgrade from the lowest-scoring line or the backlog there (code in engine/, not a one-off hack), log what changed, and let later runs fill in the views/watch % so upgrades are judged by numbers. Never post a video that scores lower than the last one on the same format without fixing it first. Keep re-trying blocked things each run (other animation engines once npm/cdnjs are allowed, Trial Reels, new voices) without retrying failed posts more than once.

## Novitckii animation styles (user, 2026-12-10 23:40 UTC: "do this" with novitckii.com/resources/animation-skills and /animation-styles)
Source: github.com/artemnovitckii/claude-animation-skills (MIT). Code vendored in workshop/animation-skills/ (LICENSE kept, example audio removed); SKILL.md copies also in references/novitckii/. User approved running it (2026-12-10 23:45 UTC).
- **/stick-figure engine WORKS here** (canvas + the global Playwright): copy `animation-skills/skills/stick-figure/engine/template` to a new reel folder, write `script.json` (+ `captions.json`), delete `audio/words_ref.json`, rewrite `web/shots.js` (and props in `web/env.js`/`chars.js`) for the new story, then `python3 engine/stickfig.py <reel>` (our voice.py narrator + estimated word times + their audio.py music/SFX + their render.js). Stills: `NODE_PATH=$(npm root -g) node animation-skills/skills/stick-figure/engine/tools/render.js stills 1.5,9` from the reel folder. Rendering is slow on this 2-CPU box (blur-heavy shots can take ~5 s a frame): run segments in the background with nohup and keep the run going; budget ~20 min for a 40 s reel. Tested end to end 2026-12-11 on the kit's pirate example (41 s, no blank/frozen frames, -14.2 LUFS). Speed tip: `ctx.filter = 'blur(...)'` over a whole background is what makes a shot crawl (~5 s/frame in software canvas); blur a small pre-rendered layer instead. Never post the kit's own example: write our own script, characters and shots.
- **ALL kit skills work now** (user allowed npm + cdnjs, 2026-12-11): start with `source engine/kitenv.sh` (routes npm through the proxy, links Playwright to the pre-installed one, points HyperFrames at the pre-installed Chromium, installs three.js + GSAP once; never run "playwright install"). Then e.g. `python3 animation-skills/skills/low-poly/build.py spec.json` (spec fields in each SKILL.md; "out" = output path). Tested: kurzgesagt 4 s in 12 s, low-poly 4.8 s in 1.5 min. The 3D explainer (zach-d-films) renders with `node render.mjs` from a copied engine folder (see its SKILL.md; set GL=swiftshader if WebGL fails). These templates are SHORT scenes (4-5 s): for a full Reel, copy the template into projects/NN-name/, extend it into a shot list (one scene function per shot), and add our narration/captions/sound (film2-style voice from engine/voice.py, mix with ffmpeg at -14 LUFS). Our own script, characters and scenes only: never post the kit's example scenes (Hachiko platform, pirate, armour) as they are.
- Kokoro voice/word-timing extras (`setup.sh --voice`) need pip; still use our engine/voice.py instead.
Use these as formats in the "Copy proven formats" rotation:
- **What-if 3D cartoon explainer** (zach-d-films.md): hook question -> "some people think..." -> a "But" twist (dip to black on the "But" cut) -> examples that build -> the mechanism (longest shot) -> payoff that answers the hook. ~2.5 words/s (70-90 words for 30 s), a new shot every 2-4 s cut on caption beats, slow motion on impacts, short shake, sparks, a red force ripple, bright blue studio sky, 1-3 word white bold captions. Facts checked.
- **Stick-figure explainer** (stick-figure.md): bright saturated cartoon world, thick ink outlines (#221c22), big white heads with expressive faces, soft contact shadows, slow push-ins + handheld drift, WHIP transitions with motion blur, 1-2 word lowercase captions without punctuation, SFX under the voice (gain ~0.38), a quiet plucked underscore ducked under the voice. 110-120 words for 38-40 s, 10-12 setups, hook in action on frame 1. (The user called our OLD stick figures sloppy, so match this polished version or skip it.)
- **Low-poly PS1** (low-poly.md): chunky pixels, wobbly vertices, dithered colour, flat warm light, small yellow captions. Strong fit for horror (PS1 horror is a popular look): try it for a horror Reel.
- **Kurzgesagt-style flat vector** (kurzgesagt.md): deep purple space, flat planets lit from one side with a dark crescent and soft glow, bright label tags, one white caption at a time, everything to scale and numbers checked. For space/science facts.
- **Voxel build** (minecraft.md): 16x16 blocks dropping in with a bounce, dust puffs, warm windows, pixel-font line then a big one-word payoff. For satisfying build/loop Reels.
- **Dan Koe line art / minimal graphics** (dan-koe.md, minimalistic-graphics.md): thin white lines on pure black, one dot that grows/branches or hops up steps, 1-2 quiet lowercase lines. For short motivational/"one idea" loops.
- **Graph / map route / exploded breakdown** (graph.md, map-route.md, breakdown.md): number count-ups with a self-drawing line, a route drawing across a 3D city with an ETA card, a phone exploding into labelled layers. For ranking/fact Reels; never invent numbers.
Already ported into film2: `tr="whip"` on a shot = whip transition with motion blur + whoosh; dips to black; 1-3 word captions; hand-drawn boil. Port more pieces (PS1 dither + vertex wobble, flat-vector space scene, bright cartoon template) the first time a Reel uses that style, and keep them in engine/.

## Human-made feel (user, 2026-12-10 23:30 UTC: "make sure the animation is nice and looks like a person made it, same with the voice and everything else")
Every Reel must look, sound and read like a person made it. Check each point before posting; if one fails, fix and re-render.
**Animation**
- Hand-drawn "boil" is on in film2 (edges wobble ~1.5 px on twos, 12 fps). Keep it; never ship machine-still drawings.
- Vary the camera: not the same push-in on every cut. Mix holds, slow pans, a whip or a rack-focus feel; let some shots breathe and cut others hard on the beat.
- Vary shot lengths (some 1.2 s, some 3 s) to the rhythm of the voice, not a fixed timer. Characters move with anticipation, overshoot and settle (animation-director principles.md); something small is always alive (dust, flicker, breath).
- Composition like an illustrator would: clear focal point, rule of thirds, silhouettes readable at phone size, a deliberate colour palette per video. Add small hand-made details (scuffs on the door, a drawing on the fridge, a mug on the table) so rooms look lived in, not generated.
- Look at the contact sheet and at least 6 full-size frames every time. Anything that reads "template" (same layout every shot, symmetric emptiness, plastic gradients) gets reworked.
**Voice**
- film2 now reads each shot as one utterance (natural intonation and pauses across sentences). Write narration the way people talk: contractions, short and long sentences mixed, the odd fragment ("Two notes. That's it."), no list-like rhythm, no stiff words.
- One narrator voice per series, no pitch shifting on the narrator. Keep trying improvements (better Kokoro voice blend, speed 0.9-0.97 per mood, a soft breath before the hook) and keep whichever sounds most like a real storyteller.
- Pronunciation: listen-check every name, number and odd word through voice.clean(); add fixes to EXTRA.
**Sound and text**
- Sound effects land on the action frame, ambience never silent, voice clearly on top (about -14 LUFS).
- On-screen text: short, natural, no AI tells. Captions and every comment/reply pass ig-human detect.py.
- Never claim it isn't AI-assisted; the YouTube description keeps "Narrated with an AI voice. Original content."

## Copy proven formats (user, 2026-12-10 23:20 UTC: "no, just copy other people's formats")
This replaces my own topic list and the scheduled prompt's 2:1 horror mix. Don't invent formats or topics. Every new Reel is modelled on ONE specific video that is doing well for another creator RIGHT NOW (horror or any other topic), found in the trend step:
1. Find it: viral Shorts/Reels lists (hooked.so viral videos, virlo.ai trending, trend roundups, creator newsletters, news articles about a viral clip), preferring faceless/narrated/animated videos posted in the last 1-7 days with views far above the creator's usual (outlier). Read the page; don't log in or scrape.
2. Write a "reference" block in projects/NN-name/score.md: link, creator, views, length, hook (first line), beat structure, cuts per second, on-screen text style, visual style, ending/CTA.
3. Make our own video with that exact FORMAT: same structure, hook pattern, pacing, length, text style and look. Our own script, topic angle, characters and drawings: never their script, footage, characters, voice or music (YouTube demonetizes/strikes re-uploads, and Instagram suppresses them).
4. Log the reference link in log.md next to the post. Keep making more of whichever copied formats earn the most views per post, likes and follows; drop formats that flop twice.
Horror is fine when the copied format is horror, but it is not required. Fact videos still get every fact checked against a source (captions/<slug>.txt). For non-horror looks, build engine templates (e.g. engine/bright.py) that match the reference's look.

## Format ideas (fallback only, when no fresh reference video is found; user 2026-12-10 23:00 UTC: "copy other creators' formats and do stuff that gains views, likes and subscribes")
Every new Reel uses a format that is already winning for big faceless/AI-animated channels, in our noir look and our winning story shape (a parent's private ritual copied by something in the house). Copy the FORMULA only, never anyone's script, characters, footage, voice or music. Rotate in this order and record the format in the leaderboard; after ~3 posts each, keep the 2 formats with the best views per post + avg watch and drop the rest.
1. **Story Part 1 / Part 2 serial** (micro-drama style, our proven winner): cliffhanger + binary vote. Part 2s of anything at 2x median come first, as before.
2. **"N stages of ..."** (stage template, Reel 16): denial -> acceptance, strongest beat last.
3. **Talking object POV horror**: a household object narrates in first person ("I'm your baby monitor. At 3:12 AM I saw..."), 30-45 s; hook = the object's identity + one wrong detail in 2 s; the twist subverts the setup; last line doubles as the comment ask. Needs a calm, slightly odd narrator voice and the object drawn in noir light.
4. **Countdown "3 signs it's not really Mom"** (fits the Daily Ranks name): number + stakes in the hook, each sign creepier, #1 the worst, end "which one got you?" plus a vote.
5. **Rapid-fire unsettling facts** (20-30 s, a new fact every 5-7 s, made to loop): only facts checked with a source, noted in captions/. 
6. **Seasonal** (Christmas Eve horror Dec 22-24; "2026 Wrapped: our scariest stories ranked by your votes" Dec 26-30).
Growth basics on every Reel: visual change every 2-3 s, hook + threat visible in the first 2 s, under 45 s unless it's a story Part, end on a loop or a one-word vote, first comment asks the vote, ask for a follow only when Part 2 is promised ("follow so you don't miss Part 2"). Legit growth only: no bought views, bots, pods, follow/unfollow or spam.
Sources: https://virvid.ai/blog/viral-shorts-structures-faceless-2026 , https://james-palm.medium.com/how-talking-objects-are-getting-4m-views-on-youtube-shorts-while-faceless-channels-die-38e12e332c0a , https://outlierkit.com/resources/youtube-drama-trends-2026/

## Story teasers
`python3 engine/teaser.py videos/NN-name-partK.mp4 stories/NN-name-partK-teaser.mp4 --secs 24 --line "VOTE ON THE REEL"` cuts the first N seconds and ends on a 3 s held frame with a burned-in line (Stories are 3-60 s; stickers aren't possible via the API).

## Run rules learned from our own numbers (2026-12-10, user: "evolve and become better")
Every hourly run follows these on top of the scheduled prompt. Update this section when the numbers change.

**Posting reliability**
1. Before posting, run `python3 engine/prepost.py videos/NN-name-partK.mp4 --fix` (Meta-safe encode: closed GOP, ~4.5 Mbps, AAC 48 kHz, faststart). Keep the file under 20 MB when you can (`-b:v 3000k` is fine for our dark scenes), so it can also be served from jsDelivr.
2. **Media host (from 2026-12-10):** Instagram's servers can no longer fetch from raw.githubusercontent.com. Use the GitHub Pages URL `https://dailyranks.github.io/Ranksfolder/<path>` (e.g. `.../videos/14-porch-light-part1.mp4`) for Instagram and YouTube. Pages has to be switched on once by the user (repo Settings > Pages > Deploy from a branch > main, / (root)); `.nojekyll` is in the repo so files are served as-is. A new push takes ~1-2 min to appear on Pages, so post a minute or two after pushing. If Pages is not on yet, notify the user instead of retrying raw URLs. Old rule, kept for reference: post with an immutable URL: `https://raw.githubusercontent.com/dailyranks/Ranksfolder/<commit-sha>/<path>`. If Instagram returns `container status: ERROR` or "could not fetch media from this URI", the problem is the host, not the file (diagnosed 2026-12-10: Meta's fetcher can no longer download from raw.githubusercontent.com). jsDelivr does NOT work as a fallback: it refuses GitHub repos over 50 MB and ours is ~740 MB. Don't retry the same host in the same run; the fix is a different public host (see log.md).
3. **Pending Instagram Reels go first.** If `log.md` lists a Reel under "Pending Instagram", the next run posts that one (one try) instead of rendering a new Reel. Don't stack more unposted Reels behind it.
4. If every Instagram attempt fails across 2 runs in a row (different files and hosts), treat it as a platform/Windsor problem: stop Instagram attempts, notify the user, and keep doing comments, YouTube and research. Windsor support ticket 68708977 covers the 2026-12-10 failures.

**What makes a Reel do well (our data, 15 Reels)**
5. Space Instagram Reels 60+ min apart. The two posted 35-40 min after another Reel (Page 13, The Wave) got 17-48 views; Two Honks, posted 60 min after the previous one, got 123.
6. Length 30-38 s for a Part 1. Two Honks (32.7 s) holds ~35% on average; The Wave (47.5 s) ~21%, Grandma's Carol (51.9 s) ~19%. Cut the setup to 2 lines max: hook, one line of ritual, then the break.
7. The threat must be visible and moving in the first frame (a silhouette in light, eyes, something already wrong), not just a mood shot. The best noir hold (Two Honks) opens on headlights and a honk.
8. Keep the winning shape: a parent/grandparent's private ritual faked by something in or at the house, binary vote. Rotate who is faked and *how* it's faked (sound, light, gesture, object), and stop opening every story with "X is somewhere else": use it at most every other Reel.
9. Noir vs old style: the old-style family Reels still hold longer (15-22 s) than noir ones (9-11 s). Noir stays (the user asked for it), but every run improves one thing that makes noir easier to read on a phone: brighter rim light on silhouettes, bigger subjects, fewer near-black frames.


## 2026-12-10 user direction: "fix the videos, evolve, copy formats you see online, fix the voice, not just horror"
**Content mix from now on: 1 of every 2 Reels is NOT a horror story.** Rotate the non-horror slot through formats that work for faceless
channels (copy the FORMULA and LOOK only): ranked countdowns (`fmt="ranks"`, below), "5 stages of ..." (this week's Instagram trend),
would-you-rather / this-or-that votes, unsettling or surprising facts, strange history, mysteries, quizzes ("only 1% get #3"),
satisfying loops, seasonal moments (Christmas, New Year's countdowns, year-end "Wrapped"-style rankings). Pick from trends.md each run;
build a reusable template in engine/ for every new format. Facts are checked and sourced in captions/NN-name.sources.md before posting.

**Voice (engine/voice.py), fixed 2026-12-10:** numbers used to be DROPPED from the narration (Footprints said "bare footprints" with
no "12"); now digits, years, %, $, "#1", ordinals and "11 PM" are spoken. Heteronyms (close/read/live/tear/wind) are chosen from
context. Unknown words try stem+suffix before anything else. `run.py` now REFUSES to render if any word would be spelled out letter by
letter: add `pron={"word": "phonemes"}` to the story (misaki US phonemes, e.g. "Oymyakon": "ˌYmjəkˈɔn") or reword.
Check any script first with `DRY=1 SHOW_VOICE=1 ONLY=<slug> python3 engine/run.py out` (prints exactly what the narrator will say).
Captions are timed by phoneme length now (closer to the speech than letter counts).

**Ranks format (`fmt="ranks"` in a story dict, rendered by film2):** `series` pill text, `pill` colour, optional `meter`
(range, ticks: a left-edge gauge that moves between items), `ask` / `ask_foot` / `outro` for the end card, `horror=False` (lighter
drone), `amb="wind"` etc. Per shot: `rank=N`, `label`, `stat` (+ `unit`, ticks up to the value), `sub` (date/source line), `prev`
(where the meter starts). Each rank shot automatically gets whoosh + impact + counter ticks. Scene `polar` (aurora, ice, cabins with
smoke, research station, satellite, wind, frost) is the first non-horror scene; add a scene per topic in the same lit, textured style.
Next improvements: split each rank into 2 shots (item reveal, then a close-up), so the picture changes every ~2.5 s, not 5.5 s.

**Scene `underbed` (2026-12-10, Sleepover P2):** POV lying under your bed. Params: jay / jay_eyes / shush (a friend lying beside you,
rim-lit by the door), hand (a hand sliding onto your wrist), bag / unzip / bag_eyes (sleeping bag on the floor with eyes in the hood,
unzips and sags), feet (bare feet slide in to the bed), kneel, head (a head lowers into the gap, hair hanging) + eyes / grin.
New sfx `zip` (accelerating zipper teeth). Note: renders now take ~8 min; the Bash tool caps a foreground call at 10 min, so start
`run.py` with nohup in the background and poll the output folder.

**Scene `desert` + `heat_haze` (2026-12-11, Reel 19 Hottest Ever):** one motivated source (the sun: sun, sun_x, sun_y), `dusk` 0..1 (white-hot noon
to low orange sun), `dunes` (3 layers with lit crest rims + near wind ripples), `flat` (cracked salt flat), `rock` (red mesas), `town` n (flat-roof
houses + swaying palms), `sign` (roadside sign), `yardang` (wind-carved ridges), `sat`, `dust`, `mirage` (sky reflected below the horizon).
`heat_haze(img, t, s, y0, y1)` in noir.py is reusable on any hot scene: rows wobble like air over hot ground. Ranks Reels now give each
rank 2 shots (reveal + a closer push-in with one extra fact) so the picture changes every ~2.5-3 s.

**Scene `walkie` + `static` sfx + radio voice (2026-12-11, Reel 20 Walkie):** close-up on a nightstand: a kid's walkie-talkie (LCD + LED
practicals) against a soft moonlit window, your little brother asleep in the out-of-focus foreground. Params: rx (receiving: LED red and
pulsing, LCD bars jump), kid / kid_eyes (closed-eye lines, breathing blanket, eyes open), hand (your hand easing toward the talk button),
wide, lamp. `static` = squelch click + band-limited hiss with crackle + roger beep. Any `say=` shot with `radio=True` runs the line through
`voice.radio()` (band-pass 350-2800 Hz, soft clip, hiss): use it for walkie, phone-speaker, baby-monitor or intercom lines. New vote icon `radio`.

## Night sky scene (Reel 21, 2026-12-11)
noir `sky`: star field + cached Milky Way texture (soft dust lanes), meteors streaming from a radiant (`rx`, `ry`, `rate` 0..1, `col`), `noir.meteor()` draws one eased streak (fast start, ease-out, growing tapered trail, flare-and-burn-out head) and is reusable in any scene; `fireball=<sec>` fires a big green fireball at that time on the shot clock (film2 now passes `_tl`, the shot-local time, to every scene, so any scene can time an event inside a shot); `comet`, `asteroid` (shaded rock lit from one side, rim light, craters, shedding grit), `people` + red `lamp`, `moon`, `snow`, `trees`, `warm` (summer tint), `radiant` marker. Sound: `amb="night"` (cold open-field air) and sfx `streak` (airy meteor swoosh with a glassy shimmer). Ranks template works with any unit (`unit="/HR"`, meter range 0..160).

## Video call scene (Reel 22, 2026-12-11)
noir `videocall`: your phone held in both hands at night; the screen is a live video call (`_call_screen`): Mom in a dim hotel room lit from below by her own phone, a bathroom doorway behind her (`door` 0..1), something standing in it (`fig`), mouthing her words (`mouth`), leaning forward over her shoulder (`lean`), eyes catching the light (`feyes`); `sing` moves her mouth, `freeze` makes the call stutter, `notes` floats music notes off the screen, `pip` self-view, `clock` call-timer start, `name` caller name. Video-call look = downscale/upscale softness + per-frame noise. Sound: sfx `lullaby` (original music-box phrase). Use it for any "on the call / on FaceTime" horror or for split-screen formats. Vote icon `phone` (hang-up handset).

## Gamer scene + live search bar (Reel 23, 2026-12-11)
noir `gamer`: over-the-shoulder gaming setup at night; the monitor is the only light and its accent `hue` (RGB list) tints the wall, desk edge
and the player's rim, ear cups and shoulders. The screen runs `_search_screen`: `q` types itself from the shot start (~16 chars/s, blinking
caret, font shrinks to fit), result lines fade in, `chart` 0..1 climbs a trend line, `typed=1` shows the query already complete. Other params:
kid (player silhouette with headset), lean (leans toward the screen), leds (RGB keyboard/desk strip cycling), mug (steam), burst (gold
confetti + light pulse for a number 1 reveal). Use it for any "most searched / most played / most watched X" ranking (Year in Search,
Wrapped season), quizzes ("type this into Google") and internet-facts Reels. Sound: `amb="room"` (PC fan hum), sfx `keys` (typing + enter).
Ranks template: shots without a `stat` no longer get counter ticks. New vote icons `check` and `cross` for YES / NO votes.


## 2026-12-11 user direction: STORIES, NOT FACTS (overrides the 1:1 non-horror mix above)
"Just make sure to do stories not facts." Every Reel is a narrated story. Default: horror stories in the winning shape (a trusted person
or private family ritual that something else knows, ordinary home at night, impossibility in the first 2 s and visible in frame 1, binary
vote at the end). Story-shaped formats copied from other creators are fine (POV, "5 stages of ...", choose-your-path, Part 2s). No ranked
countdowns, fact videos, quizzes or "most searched" lists. The ranks template and the polar/desert/sky/gamer scenes stay in the engine
(scenes can be reused as story locations), but do not make fact Reels with them.

**YouTube visibility check exception (user 2026-12-11):** JbZFTc9Eh-U (5 Coldest Temperatures Ever) was made PRIVATE on purpose. Never set it back to public. Fact/ranking Reels never go to YouTube.

## Sound without ears (2026-12-11, Reel 24)
- sound.py: every sfx event now goes on an effects bus -> high-pass 45 Hz, low-pass 11 kHz, small presence dip (2.2-4.2 kHz) so effects
  never mask the narrator, then `space()` = synthetic room reverb (early reflections + filtered decaying-noise tail; ROOMS per ambience).
  Room tone is low-passed at 6.5 kHz (the moving-average `lp` leaked hiss across the whole spectrum).
- `sound.report(wav, events, png)`: per-cue peak/RMS/centroid, flags QUIET (< -38 dBFS RMS) or HOT, and a spectrogram PNG with cue
  markers. LOOK at the spectrogram before posting: a solid bright block up to 12 kHz = harsh hiss.
- voice.radio(): hiss/crackle now band-limited to the speaker band (was white noise = a harsh full-band block on every radio line).
- New sfx `bell` (sleigh bell by modal synthesis: inharmonic brass-shell modes + pellet click, 3-4 jingles per shake).
- `AUDIO_ONLY=1 ONLY=<slug> python3 engine/run.py OUT` re-mixes the sound of an already rendered OUT/<slug>-partN.mp4 in ~1 min.
- engine/stills.py <slug> <dir>: one still per shot + sheet (no captions) for the review step.
- New noir scene `roof` (attic skylight over your bed: snowy roof, brick chimney, footprints, frost, thing on the glass holding a
  sleigh bell; params prints/fig/feyes/lean/bell/ring/hand). Slow (~1.5 s/frame) because frost is recomputed per frame: cache it next time.

## 2026-12-11 RESEARCH RULES (read research/2026-12-11-make-videos-better.md)
- Narration 35-45 s (~95-115 words), story end=3.0 (not 4.5), last shot returns to the hook location so the Reel loops.
- film2 AUTO-CUT gives a visual change every ~2.2 s on long shots automatically; add nocut=True to a shot only when a long hold is the point.
- Every flash shot gets an automatic HUSH (room drops 0.55 s before the scare). Put "..." before the reveal line; one-word sentences on the peak.
- Hook shot: zoom >= 1.3 on the impossible thing so it reads at phone size.
- After every render: sound.report() on the final wav (no PHONE-INAUDIBLE, nothing QUIET) and look at the spectrogram.
- REAL FOLEY (user allowed CC0, 2026-12-11): workshop/sfx_cc0/ holds Kenney RPG Audio + Impact Sounds (CC0, SOURCES.md). New sfx names:
  steps (recorded wood floor), steps_snow, steps_carpet, steps_grass, steps_concrete, steps_slow (pitched down, heavy: something big),
  door_open, door_close, cloth, latch, glass, thud_wood; `creak` is now a recorded creak pitched down 4 semitones. Synthesis stays for
  stings, drones, bells, radio. Add more only from clearly CC0 packs and list them in SOURCES.md.

## Frozen pond scene + automatic sound QC (Reel 26 Thin Ice, 2026-12-11)
- New noir scene `pond`: view="bank" (from the shore: moon + its reflection streak widening toward us, far treeline + tiny warm cabin,
  skate scratches/snow streaks, Dad big in the left foreground with a beanie and flashlight, dead reeds; params dad, dadice, beam, under,
  near, scarf, feyes, crack, thumps=(times,), skates) and view="down" (black ice with bubbles + old cracks, your skates, a hand under them).
  Static layers are CACHED (`_pond_bg`), so frames cost ~0.2-0.4 s: the 45 s Reel rendered in ~11 min (roof scene was ~1.5 s/frame).
  Pass time lists as TUPLES (thumps=(0.32, 0.87)): a 2-number LIST is treated as a [from, to] tween by film2/stills.
- New sfx `ice_thump` (two stomps from under the ice: deep boom + pitched-down CC0 wood knock + dispersive "pew"), `ice_thump1` (one),
  `ice_crack` (snap + splinter ticks + long pew); `sound.ice_chirp()`; ambience `ice` (still air + distant ice singing); room `ice`.
- film2 now runs sound.report() on EVERY render and writes OUT/<slug>-partN-sound.txt + -sound.png (spectrogram) next to the video.
  Note: the report measures the final mix, so cues under narration read HOT from the voice peaks; look for clipping (must be 0),
  QUIET/PHONE-INAUDIBLE flags and a full-band hiss block in the PNG.

## Story lint in run.py (2026-12-11 11:35 UTC)
run.py now lints every story before rendering (also in DRY mode): STOPS when a mid-story shot is a plain BLACK screen under more than
5 narrated words (a dead visual that holds the line the viewer should SEE; Candle, Sleigh Bell and Lullaby P1 all had one;
LINT_OK=1 forces), and warns on a hook card over 6 words, narration outside ~85-130 words, a last shot that is not back at the hook
scene (no loop) and no "..." pause in/right before the first flash reveal. Short black beats ("So who | is at the *table?*") still pass.

## Photo album scene (Reel 28 Monthly Photo, 2026-12-11)
- New noir scene `photos`: the same hand-held phone as `videocall`, showing a shared album. view="grid" (12 monthly tiles, centre-cropped,
  sel = highlighted month (tween it to scroll), new 0..1 = tonight's photo fades into the empty DEC tile with a "Dad added 1 photo" banner) or
  view="photo" (kind="drive" m=1..11 hand=0/1: you at the end of the driveway, flash-lit, a pale thing one step closer each month;
  kind="room": you asleep, the thing reflected in the window holding a phone with its flash). flashk 0..1 = a camera flash behind you.
- Photos are STILLS, so `_photo()` is lru-cached: frames cost ~0.5-1 s. `_stamp()` burns an orange digital date stamp into a photo.
- New sfx `shutter` (band-passed two-blade click, 1.5-6 kHz so phones play it). Reusable for any camera/photo story.

## Per-shot ambience + honest spectrogram (2026-12-11 13:40 UTC)
- Set `amb_map=True` on every new story: film2.amb_segments() gives each location its own room tone (SCENE_AMB: kitchen/living/stairs =
  `house`, pond = `ice`, polar/desert/snowyard = `wind`, sky/driveway/porch = `night`, gamer = `room`, candle = `storm`; black/face/phone/
  photos/videocall shots keep the previous bed). A shot can force one with `amb="..."`. sound.build() takes a list of (start_s, kind),
  builds each bed once (seeded per kind so a place sounds the same when we cut back) and crossfades them over 0.35 s. Effects reverb uses
  the room we spend longest in. A single kind still works exactly as before.
- New ambience `house`: fridge hum with 120/240/360/480 Hz harmonics (phones can't play 60 Hz), faint wall-clock tick every second,
  the odd settle tick.
- `wind` no longer uses a 12-tap moving average (it leaked hiss to 12 kHz): low body + a gust-swept 450-1500 Hz howl.
- sound.report() spectrogram now has a FIXED 75 dB colour window under the loudest bin. Before, auto-scaling painted -50 dB room tone as a
  "bright block"; now a bright block up to 12 kHz really means hiss.

## Roof scene cached (2026-12-11 14:40 UTC)
- `sc_roof` static layers now come from `_roof_static(frost)` (lru-cached): ceiling planks, sky + moon + roof/chimney, skylight mask,
  frost noise, and the whole post chain (frost tint, glass streak, frame, moon shaft, blanket). The post chain is only `img*(1-a)+c*a`
  and `img+a` ops, so it folds EXACTLY into one per-pixel affine map `img*A + B` (A, B found by running it on all-0 and all-1 images).
  Output is identical (max diff 2e-7); 0.87 -> 0.43 s/frame. Use the same trick on any scene whose foreground overlays don't move.

## Roof scene Part 2 states + stills PART (2026-12-11 15:40 UTC, Reel 29 Sleigh Bell P2)
- `roof` params: open 0..1 (skylight pane lifts from the bottom: moonlit lifted edge, a band of raw night with no glass/frost, snow falls
  INTO the room onto the blanket), inside 0..1 (the thing is in the attic: thin hunched torso bent in from the ceiling, head hanging over
  you with a moon rim, one spider arm down to your pillow; lean 0..1 brings the head closer), pbell 0..1 (Dad's sleigh bell lying on
  your pillow under its fingers; ring swings it). Static layers stay cached, so the 49 s Reel rendered in ~15 min.
- `PART=2 python3 engine/stills.py <slug> <dir>`: stills.py now honours PART (Part 2s share the Part 1 slug; before, it always drew Part 1).

## Videocall scene cached (2026-12-11 16:40 UTC)
- `sc_videocall` (Lullaby P1/P2, and the parent-on-a-call spin-off due next) now draws the phone body, rim, call buttons, hands +
  screen-lit thumbs and blanket ONCE (`_vc_static()`, lru-cached) and shifts them by the whole-pixel hand sway/bob (`_vc_shift`,
  warpAffine INTER_NEAREST; hands use BORDER_REPLICATE so the frame edge never shows a gap). 0.47 -> 0.30 s/frame (Part 1 look) and
  0.46 -> 0.29 (Part 2 self-view). Output vs before: mean abs diff 1e-4; only 1-px anti-aliased rings on the three call buttons differ.
- Same recipe for any scene with a hand-held prop: draw at zero offset, cache, shift per frame.

## Function words + heteronyms (2026-12-11 17:40 UTC)
voice.py now reads function words the way misaki (Kokoro's own phonemizer, which the model was trained on) does: article "a" = ɐ (was the letter "ay" in every line), "an" = ɐn, "the" = ðə before consonants / ði before vowels (was always "thee"), "to" = tə / tʊ, "used to" = jˈust. New heteronym rules: wound (past of wind vs injury), use / excuse (noun after no/an/the...), dove (he dove), bow (bow your head), bass (bAs), does (the does), lead (pencil lead). PRON overrides still win. Test: 43 sentences in log 17:40 entry all correct; synthesis level and length unchanged (4.60 vs 4.62 s). Already-rendered Reels keep their old audio (re-voicing would shift shot timing).

## Times, years, titles + voice_test (2026-12-11 18:45 UTC)
- Bug: the function-word rule (17:40) reduced the "A" in "2:14 AM" to a schwa ("two fourteen uh-em"). Now a capital "A" before "M" is the letter (ˌA ˈɛm).
- Bare years read as years: "Driveway 2026" = twenty twenty six, "1999" = nineteen ninety nine (was "one thousand nine hundred..."), unless a counted noun follows ("1500 people").
- Dr./Mr./Mrs./Ms./St. before a name expand to Doctor/Mister/Missus/Miz/Saint (no full-stop pause).
- NEW `python3 engine/voice_test.py` (10 cases, no audio, ~5 s): run it after ANY voice.py change; it must say 10/10 pass.

## Christmas tree scene (Reel 30 Pickle, 2026-12-11 19:40 UTC)
- New noir scene `tree`: living-room Christmas tree at night (7 drooping tiers, 5,200 needle strokes, hollow dark core, 16 glass ornaments
  with one glint each, presents, star), Dad asleep in a wing chair at right (red plaid flannel, beard, warm rim from the tree, chest rises
  with the snore), moonlit snowy window behind. Params: py 0..1 (glass pickle position: 0 by the star .. 1 lowest branch), pk, arm 0..1
  (a long pale arm slides out of the dark core and its fingers close round the pickle; it fades in from the dark with an alpha ramp),
  teyes + ey (two eyes in a soft dark pocket inside the branches), lights 0..1, dad, dadeyes, sway 0..1 (ornaments + pickle swing).
- Static layers (room, tree, ornaments, presents, chair, light positions) are built ONCE in `_tree_static()` (lru-cached): ~0.3 s/frame,
  the 51 s Reel rendered in 12 min. `_pickle()` draws any hanging glass ornament (reusable for other ornament stories).
- SCENE_AMB "tree" = house. Reuse for any Christmas-tree / living-room-at-night story (felt reindeer, bitten cookie, Christmas loop).

## Real "..." pauses (2026-12-11 20:40 UTC)
- Measured with a silence detector: Kokoro reads a mid-line "..." like a comma. "Last night... halfway down." had 0 ms of silence
  (same as with a comma); "Then... a long pale hand" too. So the research rule "use ... before the reveal" never produced a pause.
- film2.plan() now splits a narration line after every word ending in "..." / "…": each part is its own utterance (the first keeps
  its trailing intonation) with DOT_PAUSE = 0.45 s between them (+ the 0.25 s voice tail = ~0.7 s of room tone). Caption words are
  timed per part, so captions stay in sync after the pause. A leading "...and" is unaffected. DRY voice check unchanged.
- Re-rendered Sleigh Bell P2 and Pickle with it (next two posts).

## Voice audit: guessed words + heteronyms (2026-12-11 21:55 UTC)
- `python3 engine/voice_audit.py` sweeps every line of every story and prints (1) words NOT in the dictionary that voice.py built from
  stem+suffix or a compound split ("GUESSED"), and (2) every word with more than one real reading (stress-only variants skipped) with
  its neighbours and the reading chosen. First sweep: 9 guesses (all fine except "halley" in a shelved fact Reel) and one real bug:
  "No one lives out here" (Footprints) was read as the noun lIvz. Fixed: `lives` is the verb unless an owner/number comes first
  (their/nine/saved lives); `live` is the verb unless it's the adjective (a live camera, it's live, go live). voice_test 14/14.
- run.py's DRY voice check now also prints every GUESSED word for the Reel being rendered: look at each before rendering.

## Landline scene + phone-bell sfx (Reel 31 Two Rings, 2026-12-11 22:40 UTC)
- New noir scene `landline`: view="wall" (dark kitchen corner: cream wall phone with a green caller-ID LCD, handset on the side hook
  with a coiled cord, answering machine on the counter with a red LED, and through the doorway Mom asleep on the couch in blue TV
  flicker; params ring (handset rattles + LCD pulses), lcd, who ("MOM CELL"), calls ("RING 2"), mom, momphone (her lit phone on her
  chest; 0 = gone), momeyes, led, machine (recording: tape window glows, LED solid)), view="id" (full-frame caller-ID LCD: who/when/
  calls in big segment text, readable at phone size) and view="pantry" (turning round: pantry door opens on a tall thing holding a lit
  phone, the screen the only light on its fingers; open/figure/feyes/tphone). Static kitchen + Mom are built once (`_ll_static`,
  lru-cached): 0.14-0.38 s/frame, the 55 s Reel rendered in ~9 min. `_ll_lcd()` is reusable for any LCD/caller-ID/alarm-clock display.
- New sfx `ring` / `ring2` / `ring3` (old electromechanical phone bell by modal synthesis: a clapper hitting two steel gongs ~20x a second,
  inharmonic modes 1.2-5.5 kHz so it reads on phone speakers; one burst = 1 s, bursts 2 s apart) and `machine` (answering machine:
  relay clack, tape whir, 1 kHz beep). SCENE_AMB landline = house.
- Hook framing lesson: the hook card sits at ~25-40% of the frame height; put the impossible detail (here the LCD) BELOW it
  (cam cy ~0.33 clamps to the top of the canvas) or the card hides the very thing frame 1 must show.

## Frame-1 check before animating (2026-12-11 23:45 UTC)
- `python3 engine/hookframe.py <slug> <dir>` (PART=n for Part 2s; also runs automatically at the end of engine/stills.py) renders in ~2 s,
  with no voice synthesis, the exact frame 1 (hook camera, grade, pill, hook card) next to the clean frame and the last shot's final
  framing, saves hookframe.jpg, and prints: card = share of the strong, bright shapes in the safe column that sit under the hook card
  box (y 430-780); below = share below the card (y 800-1450); loop = mean difference between frame 1 and the loop end.
- WARN when card > 0.40 (move hook cam cy), below < 0.25, or loop > 0.18. Calibrated on Two Rings: the framing that hid the LCD
  (cy 0.42) scores card 0.52 = WARN; the fixed one (cy 0.33) 0.27 = OK. Posted Reels: 0.03-0.28, loop 0.08-0.14.
- Catches at the stills stage what cost Two Rings a full re-render.

## Bedroom-door POV + dead-screen reflection (Reel 32 Lullaby Part 3, 2026-12-12)
- New noir scene `bedroomdoor`: POV sitting up in bed, phone glow from your lap, your door open on a long black corridor (side walls,
  ceiling, floor in perspective) to a tiny moonlit window with mullions and a moon patch on the hall floor. Params turn 0..1 (eased
  whip-turn from the left wall with horizontal smear; tween it [0, 1] for "you turn around"), door, hall, phone. Static wall/floor
  texture cached (`_bd_static`). Reusable for any "you look at your doorway" beat.
- videocall `ended` 0..1: the call drops, the screen dies to black glass that shows a dim, blurred reflection of the self-view
  (you + whatever is behind you) with a moving glass sheen and "Call ended" in red; the self-view box fades out. Frame-1 friendly:
  a dead screen with something in the reflection reads at phone size.
- New sfx `hangup` (two falling tones 988 -> 740 Hz + dead click, phone-speaker band) and `glitch` (5 gated 1-3 kHz digital stutters
  for a frozen call). Synth only, no borrowed audio.

## Delivery pace: quicker hook, slower reveal (2026-12-12 01:45 UTC)
- voice.speak(text, kind, speed=None) now takes a per-utterance Kokoro speed (model-native, no time-stretch artefacts; cache keyed by speed).
- film2.plan(): the hook is read at voice.HOOK_SPEED 1.0 (narration default stays 0.93) so it lands sooner (measured: Two Rings hook 3.55 s -> 3.39 s);
  every part after a "..." (the reveal) is read at voice.REVEAL_SPEED 0.86 (measured: Pickle's hand line 4.29 s -> 4.61 s, heavier). Env HOOK_SPEED /
  REVEAL_SPEED override. Applies to every render from now on; the two backlog Reels (Two Rings, Lullaby P3) keep their old read.

## Caption <-> video check (2026-12-12 02:45 UTC)
- `python3 engine/capcheck.py <slug> captions/<file>.txt [PART]` before every Instagram post (and after writing each caption).
  FAIL (exit 1, don't post): line 1 misses a vote option from the story's `choice` or names the wrong next Part number; more than 4 hashtags
  or hashtags outside the last line; no "scary story"/"horror story" in the body. WARN (read and judge): a clock time or a number word in the
  caption that the narration never says (the Monthly Photo "at the fence" kind of drift). Pending Two Rings + Lullaby P3 both pass.

## Album Part 2 states + over-the-shoulder photo (Reel 33 Monthly Photo P2, 2026-12-12 03:40 UTC)
`photos` scene new params: photo view `sheet` 0..1 (iOS-style Delete Photo / Cancel action sheet sliding up, ease-out cubic), `press` (red row lights), `deleted` 0..1 (photo fades out), `empty`=1 (the month's photo without the thing); grid `cleared`=1 (every month empty), `newkind` ("room"|"behind") for the new upload; both views `typing`=1 (Dad + pulsing dots) and `msg`/`msgk` (Dad's message bubble). New photo kind `behind`: flash photo from right behind you in bed (back of your head, phone glowing at your left, long grey fingers with knuckle creases and nails over your right shoulder). Lessons from stills: chat UI must sit ~240 px above the screen bottom or the viewer's thumbs cover it; a pale hand lit flat white reads as paper/fork: keep it mid-grey with one lit edge, thick fingers, knuckle creases.

## Hold % + replay leaderboard (2026-12-12 04:45 UTC)
`python3 engine/board.py ig.json [yt.json]` (Windsor Instagram rows saved as JSON) prints per story Reel: views, average watch, REAL
length (ffprobe of the posted file via youtube_queue.md), HOLD % (= avg watch / length) and REPLAY ratio (views / reach; > 1 = rewatches),
plus before/after the 2026-12-11 research rules. First read: median hold 25% (benchmark for reach is 70%+), shortest Reels hold best in %
(Sleepover P2 37 s = 38%, Two Honks 33 s = 33%), the 50-55 s ones sit at 20-27%. Research-rule Reels: median hold 27% vs 23% before.
RULE from this: fresh Part 1s aim at ~32-38 s total (narration ~80-95 words), not 50-55 s.

## Length budget in the voice check (2026-12-12 05:40 UTC)
- Least-squares fit over the 25 posted noir Reels (story word count -> real file length by ffprobe): total s ~= 13.8 + 0.336 x words
  (max error 4.5 s; the 13.8 s intercept = hook card, "..." pauses, hush, 3 s end card). Two Honks 60 words = 32.7 s, Sleepover P2 82 = 37.4 s,
  Two Rings 117 = 54.9 s.
- CORRECTION to "Hold % + replay": 80-95 words is ~41-46 s, not 32-38 s. A 32-38 s fresh Part 1 = ~55-72 words. Part 2+: 55-92 words (<= ~45 s).
- run.py (DRY too) now prints "est N s total" and LINTs outside those word ranges per Part. Write to the budget before stills.

## Opening pace + brighter door view (2026-12-12 06:40 UTC, Lullaby P3 fix)
- Eyes review found two long near-black shots right after the hook (4.2 s + 3.8 s). Rule: no shot over ~3 s in the first 15 s; split long lines into two shots with different framing (wide -> tight push), and cut back to a face/screen between dark location shots.
- bedroomdoor scene lit higher (phone glow 0.42 -> 0.62, door-frame edge light 0.35 -> 0.55, moon window and floor patch about 1.5x): dark scenes must still read at phone brightness.
- Text near a zoomed edge clipped ("Mom"/clock at cx 0.64, zoom 1.9): keep cam cx within 0.4-0.6 when zoom > 1.6 on scenes with UI text near the top.
## Eyes review: watch the render like a viewer (2026-12-12, user: "download Claude eyes and use it to improve our videos")
- Tool: claude-eyes (github.com/moritzkremb/claude-eyes, MIT, runs locally, nothing uploaded) + whisper.cpp small.en.
  Each run is a fresh container: `bash engine/eyes_setup.sh` first (~3-4 min, idempotent: pip install pinned commit, build whisper-cli, 466 MB model).
- Gate, after check_animation and sound.report, before compressing/posting: `python3 engine/eyescheck.py <slug> <PART> <render.mp4>` (from workshop/).
  WORDS = whisper's transcript of the render vs the story text, word by word: FAIL on any wrong/missing word (this finally checks what the
  narrator ACTUALLY said, not just the phonemes we asked for). DARK >= 3 s under 20/255, PACE (shot > 3.5 s in the first 15 s; first-15 s cut rate
  < 80% of the rest), CLIP (on-screen text touching the frame edge after a camera move) = WARN: fix and re-render unless there's a reason.
  Then Read the LOOK contact sheets it prints (timestamped tiles of the whole Reel).
- First findings: Lullaby P3 + Monthly Photo P2 narration 100% heard as written. Lullaby P3 opening = 4.2 s + 3.8 s near-black door shots
  (16 cuts/min in the first 15 s vs 26 after) and the call header "Mom 1:59" cut off by 3 camera pushes -> split into four ~2 s shots,
  `bedroomdoor` lift=1 (brighter moon/phone glow + gamma: frame average 18 -> 42), recentred cams; re-rendered.
- Also useful: `eyes dna <id>` (cuts/min, shot mix, words/min, caption style, LUFS, palette) and `eyes compare REF CAND` to match a reference
  creator's pacing (index a downloaded reference only where the licence allows; never re-upload it).

## video-by-reference skill (installed 2026-12-12, user approved)
- workshop/.claude/skills/video-by-reference (MIT, ishuagrawal/skills). Read its DAILY-RANKS.md first: use it to measure reference Reels the user sends (style bible in research/refs/), copy the formula only, render with our engine.

## Mom's voice + caller-ID fit (2026-12-16 04:50 UTC, Reel Two Rings Part 2)
- `say` lines were ALWAYS the monster voice (am_fenrir pitched down + whisper double). A real family member's line now takes `voice="mom"` in the shot dict (voice.py kind "mom": af_sarah 0.88, soft high-shelf cut, light room, no pitch shift). Whisper hears it word for word. Use it whenever the REAL parent speaks; leave the copy on the monster voice so the two are never confused.
- `draw_say` strips `*` emphasis marks (they were printed literally on screen in say lines).
- `_ll_lcd` shrinks a line to fit 88% of the LCD width (YOUR CELL touched the edge); keep id-view cams at zoom <= ~1.36 because film2's auto punch-in adds more.

## Dad's voice + hiding view of the tree (2026-12-16 05:50 UTC, Reel Glass Pickle Part 3)
- voice.py kind `dad` (am_onyx 0.88, soft high-shelf cut + small room, no pitch shift): the narrator is am_michael, so a real dad's line needs a different, deeper male voice or it sounds like the narrator. Use `say=..., voice="dad"` for Dad's own lines; the copy stays on the monster voice.
- `tree` scene new params: `hide` (we're crouched behind Dad's armchair: chair back fills the lower right, tree-light rim), `dadhide` + `dadlook` (Dad peeking round the chair, finger to his lips, eye glint), `curl` 0..1 (pale fingers hook over the top edge of the chair, x 0.74-0.86 of the canvas: keep cams at cx ~0.7 so they aren't clipped), `lightsrun` 0..1 (lights come back on branch by branch, top -> bottom).
- eyescheck lessons: a monster line on radio=True right after a sting was NOT heard by whisper ("Warmer, kiddo" missing) -> keep monster lines after a flash/sting off the radio filter; "crouch behind" was heard as "crouched" -> avoid verbs whose -ed form blends into the next word.

## Opening beats as real cuts + clearer monster voice (2026-12-16 06:30-07:20 UTC, Pickle P3 PACE fix)
- film2 AUTO-CUT: inside the first 15 s the odd beats punch tighter (x1.42 instead of x1.32) and slide further (±0.08 instead of ±0.05 of the width), and every beat cut gets a short dip (0.06 s to 35% brightness), like a real shot change. Before, the eyes/check_animation detectors (and viewers) didn't see beat cuts as cuts, so long opening shots still read as one 4 s shot (PACE WARN). Pickle P3: 17 shots / avg 2.65 s -> 19-20 shots / avg 2.37 s.
- voice.py monster: echo tails 0.25|0.12 -> 0.14|0.06, tremolo depth 0.15 -> 0.10, +4 dB presence EQ at 2.6 kHz. Whisper missed "Warmer, kiddo" (monster line right after a sting) on a re-render with identical audio: the line was at the edge of intelligible. Keep monster lines short AND clear; an eyes WORDS FAIL on a monster line = clarity problem, not luck.

## Fogged window scene + glass foley (Reel 37 Window Heart, 2026-12-16)
- New noir scene `fogwindow`: your bedroom from bed at 2 AM. Right: a fogged window lit ONLY from two floors below by an orange
  sodium streetlight (glow confined to the glass), roofline/branches/lit neighbour window outside, snow in the sodium light.
  Left: your doorway open across the hall to Mom asleep by her nightlight (pale pillow, head, blanket rim). Static layers + the
  condensation texture are cached (`_fw_static`). Params: heart 0..1 (traced from OUTSIDE along a real finger path, with a soft
  fingertip behind the glass: finger, tap), mine 0..1 (your small heart), heart2 0..1 (traced on the INSIDE, crisp), hand2 0..1
  (a long grey hand pressed flat on the inside of the glass, drawn in front of the frame so it reads as IN the room, fog wiped round
  it as a print), drip 0..1, mom 0..1, steam. `_heart_pts()` / `_heart_part()` trace any heart progressively (reusable).
- New sfx `squeak` (stick-slip fingertip on wet glass: 3-6 buzzy gliding squeaks, band-passed 900-4500 Hz so phones play it) and
  `tap_glass` (two fingertip taps with a glassy ring). Reusable for any window/mirror/frost story.

## Winter-window ambience bed (2026-12-16 08:45 UTC)
- sound.py bed `winterwin`: a closed fogged window on a snowy night = wind muffled by the glass (low body + gust band under ~1 kHz),
  soft radiator tick pairs every ~2.6 s, rare tiny snow grains on the pane (3-6 kHz, very quiet), one far car hissing past on wet snow.
- film2 SCENE_AMB maps `fogwindow` -> `winterwin` (before it fell back to the plain `bedroom` brown noise). Window Heart P1 re-mixed
  with AUDIO_ONLY=1 (~1 min): clipping 0, no QUIET/PHONE-INAUDIBLE, no hiss block, -15.1 LUFS; eyescheck words 100%.

## Mom readable at phone size in `fogwindow` (2026-12-16 09:40 UTC)
- Before: Mom was a 42 px dark oval on a pillow, so "fast asleep across the hall" read as a blob (contact sheet 7-15 s).
- Now `_fw_mom()` draws her live, ~1.6x bigger: hair fanned on a big pale pillow, nightlit face in profile with a closed-eye line
  and relaxed mouth, a blanket lying along the bed, a shoulder hump that rises and falls (~12 breaths/min), nightlight rim lines.
  mom=0 leaves the made bed + pillow (no blanket blob). Rule: a parent who is "asleep in frame" must read as a person at phone size.

## Christmas Eve living-room scene `hearth` (2026-12-16 10:40 UTC, for Santa's Note Part 1, Dec 23-24)
noir.py `sc_hearth`: one warm key (a dying, unevenly flickering fire under a mantel of three stockings), a cold counter-tone window
with snow, Mom asleep on the couch under a red plaid blanket (face lit by the fire, breathing shoulder, Santa hat on the couch back),
and a foreground coffee table: cookie plate, milk, Santa's note with a pen. Params: embers, mom, momeyes, note (handwriting revealed
letter by letter), lines [...], sign (Mom's tiny reindeer doodle), pen (writing by itself, wiggles while `writing`), hand (long grey
fingers on the pen), bite (a bite with too many small teeth marks), figure + feyes (a thin thing folded inside the firebox),
stockings (sway), snow. view="note" = close-up of the card (dimmed paper so bloom doesn't blow it out) + the bitten cookie at the
bottom edge. Test sheet: projects/38-santas-note-part1/hearth-scene-test.jpg. Not yet in SCENE_AMB (add "hearth": "house" or a
fire-crackle bed when the story is rendered).

## Stairwell scene `stairwell` (Reel 39 Stair Count, 2026-12-16 11:35 UTC)
- POV from your bedroom doorway looking DOWN your own stairs (13 treads on a 1/z perspective: `_sw_y(i)`, `_sw_hw(i)`, i=0 your top
  step, 13 the living-room floor). One light: the TV at the bottom (blue, two-sine flicker) rims tread noses, balusters, Dad's face.
- Params: dad (asleep on the couch below, pillow on the armrest, breathing), tv, fig + climb 0..1 + eyes/grin (a spider-limbed crawler
  climbing TOWARD camera: head nearest = lowest on screen, back trailing down the stairs, arms alternate reach), fingers 0..1 (long
  grey fingers hooked over your top step), peek 0..1 (its head + eyes rising over your step), door 0..1 (your door edge, blurred, warm).
- Lesson from the stills: an upright `person()` on stairs seen from above reads as floating; a top-down crawler reads instantly.
  Keep the sleeping parent clear of the monster's silhouette in the hook frame (moved the couch so Dad's head sits right of the crawler).

## Hands that read as hands (`stairwell` fingers, 2026-12-16 12:40 UTC)
- Before: five smooth pale bars rising from the frame bottom = "pipes / flutes", not fingers.
- Now: TWO hands gripping the nose of your top step. Backs of the hands taper to thin wrists into the dark (only the knuckle end
  catches light), 4 fingers each hook over the edge TOWARD the camera (down on screen), 3 tapered phalanges with knuckle bulges,
  crease arcs, yellowed nails at the tips, dark contact outline, TV rim light along the fingers. The head peeks up between the hands.
- Rule: a grabbing hand must show direction (fingers pointing over the edge toward us), joints and nails; a straight even-width
  stroke reads as an object. Same fix applies to any older "fingers" drawn as plain lines.

## Heteronyms: imperative "Wind ..." and the gesture "bow" (2026-12-16 13:45 UTC)
- "Wind the music box." at the start of a sentence was read as the weather (wˈɪnd); now verb (wˈInd) when it opens a sentence before a determiner/pronoun, or follows a subject.
- "Take a bow." / "a deep bow" / "bow to" were read as the ribbon (bˈO); now bˈW. "a bow in her hair" stays bˈO.
- voice_test.py 16/16 (two new cases). Still ambiguous, reword if it comes up: "a minute crack" (tiny) reads as the time unit.

## Advent calendar scene `advent` + cached door states (Reel 40 Door Seventeen, 2026-12-16 15:20 UTC)
- noir.py `sc_advent`: your bedroom wall at 3 AM, a red cardboard advent-calendar house (doors 1-23 in a 4x6 grid, painted wreath in
  slot 24, the big arched door 24 in the green gable) lit from below by a plug-in moon nightlight (the one warm key; the card is graded
  brighter toward it and casts a shadow up-left), striped wallpaper, Mom asleep in the armchair lower-left (face in profile, open book,
  breathing). Params: opened (doors 1..N open), d17 (door 17 swinging on its left hinge), bite (hole bitten through 17's compartment from
  the wall side), peer (two small eyes in that hole), upto 17..23 (doors clicking open in a run, fractional = mid-swing), d24, eye (an eye
  filling door 24), fingers (grey fingers hooking over 24's sill toward the chair), mom, shake.
- SPEED: the first render took ~43 min because every frame redrew 24 doors x 4 full-canvas PIL layers (~1.4 s/frame). `_ad_doors()` now
  caches the whole calendar per quantized state (0.04 steps, lru 64): 0.13 s/frame after the first. Same trick applies to any scene with
  many static props whose state changes only a few times per shot.
- eyescheck.py: numbers 0-99 and "a.m."/"p.m." are normalised before comparing (whisper writes "17" and "3 a.m."; the script says
  "seventeen", "three AM"), so digits no longer show as FAIL WORDS. Door Seventeen: 81% -> 99% heard as written (the 1% = "AM" split).
## Back-seat car scene `backseat` + real car bed (Reel 41 Night Drive, 2026-12-16 15:50 UTC)
- POV from the back seat on a snowy highway at night. Static layers cached (`_bs_static`: road, snowbanks, pines, windshield mask,
  cabin), live: lane dashes rushing at us, snow streaking out of the vanishing point (`speed`), wipers on `WIPER_T` = 3.4 s of the
  GLOBAL clock, dashboard glow (amber cluster + teal screen) = the one warm key, rear-view mirror with the driver's eyes.
- Params: it 0..1 (0 = Mom driving: hair, warm skin in the mirror, warm hand; 1 = the thing: head too high, long neck, grey skin in
  the mirror, long grey jointed fingers on the wheel), tall, turn (its head turns back: eyes + grin), hand, meyes, blink, blinks 0..1
  (TWO quick blinks over the shot = Mom's sign), mom (asleep against the passenger window, breathing), momeyes, look, dash, sign.
- Camera note: at zoom 1.3 the hook cam cy clamps at ~0.385, so the mirror (y 395) always sits under the hook card in frame 1. Frame 1
  sells the card instead (driver + sleeping Mom below it); the mirror lands one cut later. Keep the impossible thing below y ~520 in
  any scene whose hook needs it visible under the card.
- Hand lesson (again): a hand seen from behind reads as a stool when the palm is a round blob with straight parallel "legs". Fix =
  back of the hand along the rim, wrist leading back to its owner, 4 fingers 25 px apart that FAN and CURL the same way in 3 tapering
  segments, nails at the tips, a soft amber rim around the whole silhouette instead of stripes.
- sound.py bed `car` rebuilt (was one loud low-passed noise): engine hum 64-256 Hz harmonics (phones can play it), tyre roar on packed
  snow (< 1 kHz), slow sway, wiper rubber squeak + rest thunk on the same 3.4 s clock as the picture; ROOMS["car"] = tiny dry cabin.
  film2 SCENE_AMB backseat -> car.

### The wrong door glows cold (2026-12-16 16:29 run)
noir.py `_ad_door`: once door 17 is open its compartment leaks a faint cold-blue light (glow + soft blue frame), so in the wide
calendar shots the viewer's eye finds THE wrong door at once instead of hunting among 16 identical dark squares. Rule for any
"one of many identical things is wrong" shot: give the wrong one a colour temperature opposite the key light (here cold vs the warm nightlight).

### The impossible thing must be LIT, not just present (2026-12-16 17:29 run, Night Drive P1)
noir `_bs_driver`: the thing's hand on the wheel was dark grey (70,70,80) on a black rim, so frame 1 showed "a driver + Mom asleep"
and the one wrong detail (long grey fingers) was invisible at phone size. Now: pale grey skin (112,116,130), fingers ~30% longer,
a soft cold pool of windshield snow-light under the hand (cold vs the warm dash = opposite colour temperature) and a thin cold
highlight down the finger bones. First try at 150-grey + 0.35 highlight bloomed into an x-ray glow: keep the impossible thing
2-3 stops above its surroundings, never as bright as the light source behind it. Rule: check frame 1 and ask "can I point at the
impossible thing in a 1-second glance at 300 px wide?"; if not, light it (value + colour-temperature contrast), don't enlarge the card.

## FORCE pronunciations + argument "row" (2026-12-16 18:45 UTC)
- voice.py EXTRA only fills words the lexicon lacks, so it can't fix a word the lexicon has but says wrong. New `FORCE` dict is checked right after a story's pron= and beats the lexicon. First entry: "solstice" (lexicon said sˈOlstəs, British "sole"; now US sˈɑlstɪs) for the planned Dec 20-21 longest-night Part 1.
- Heteronym "row": "had a row about/with", "a blazing row" = the argument (rhymes with cow, ɹˈW); seats, rows of trees stay "roe".
- voice_test 18/18.

## Pre-post guard against double posts (2026-12-16)
Runs overlap. Right before every Instagram Reel post run `python3 engine/prepost.py ../videos/NN-name-partK.mp4 --post` (after `git pull`). On top of the encoding checks it fails when the caption is missing/too long/has >4 hashtags/doesn't open with the comment ask, when log.md already has an Instagram REEL line for that video path, or when the file is a SHELVED/HELD fact video. Any FAIL = don't post.

## Music-box scene `musicbox` + key ratchet + original music-box phrase + Grandma's voice (2026-12-16 20:30 run, Reel 42)
- New noir scene `musicbox`: your bedroom at 2:20 AM from your bed. Grandma asleep in a rocking chair under the moon window (lower left,
  rocking on a 3.1 s clock, breathing, knitting in her lap), the dresser across the room with her walnut music box open on top (oval lid
  mirror, little dancer on a spindle, brass butterfly key on its right side), a warm plug-in nightlight low by the dresser, your blanket in
  the foreground. Static layers cached in `_mb_static()` (~0.4 s/frame). Params: play 0..1 (dancer spin speed), face 0..1 (dancer stops
  turned toward the chair), turn (key turns made, float: wings rotate), hand 0..1 (a long grey arm out of the gap behind the dresser,
  jointed fingers on the key, cold bone highlight + warm nightlight rim), peek 0..1 (two eyes in that gap), mirror 0..1 (a long grey face
  in the lid mirror, behind the dancer), gma, gmaeyes, lips (her lips moving), rock, shake. SCENE_AMB musicbox = bedroom.
- New sfx: `ratchet` (one key turn = 7 dry pawl clicks band-passed 1.8-7 kHz + a faint metal ring) and `ratchet3` (three turns);
  `musicbox` (an ORIGINAL 8-note phrase on comb-tine tones: sine + inharmonic 2.76x partial + fast tick) and `musicbox_wrong` (the same
  phrase, then 4 more notes that sag flat and slow down like an over-wound spring). Reuse for any toy/heirloom story.
- New voice kind `grandma` (af_nicole at 0.84, soft family chain, no pitch shift) so Grandma never sounds like the narrator or Mom.

## Hook-formula variety check (2026-12-16 21:30 UTC)
`python3 engine/hookvariety.py ["candidate hook"]` lists the last 10 story hooks with their formula and the Part 1 streak; with a candidate it says OK or REPEAT (exit 2 when it would make 3+ same-formula Part 1s in a row). Why: five Part 1s in a row opened "Don't X. <Parent>'s asleep, but Y." and two of them (Window Heart, Door Seventeen) had our slowest IG starts, while the top 3 all use different formulas. Rotate between: "Only <parent> <does ritual>. <Contradiction>." (Secret Knock), "Don't X. <Parent>'s asleep, but Y." (Pickle), a caller-ID / object contradiction (Two Rings), a timestamp opener. Run it next to hookscore for every new hook.

## Real hearth-fire bed `fire` (2026-12-16 22:50 UTC, for Santa's Note Part 1, Dec 23-24)
sound.py `fire` was lp(noise,40) + raw white-noise clicks (moving-average leaks hiss, clicks were full-band). Now a flickering low
roar (<280 Hz) + a 300-900 Hz flutter phones can play, crackles in CLUSTERS (1-5 crackles 8-40 ms apart, band 1.2-4.5 kHz, like
sap pockets), louder pops with a 140 Hz body every ~2.5 s, and a log settling (low thud + 1 s ember sizzle) every ~8 s. Energy above
6 kHz 0.40% -> 0.03%; spectrogram = separate crackle streaks over a warm low band, no hiss block. ROOMS["fire"] (rt 0.6, living
room) and film2 SCENE_AMB "hearth": "fire" wired, so the `hearth` scene gets the bed automatically with amb_map=True.

## Tooth-fairy bed scene `toothpillow` + `paper` / `cup_tip` foley (Reel 43 Paper Star, 2026-12-16 23:30 UTC)
- New noir scene `toothpillow`: your bed at 3:10 AM from your pillow (lying on your side). Moon window upper left, the door ajar with
  the warm hall light Mom leaves on (a vertical warm slit = the only warm thing), the nightstand beyond the mattress edge (lamp off,
  clear tooth cup, Mom's yellow sticky note with a red heart = Mom present-by-absence in frame 1), rumpled sheet, your pillow huge in the
  right foreground. Static layers cached (`_tp_static`, ~0.5 s/frame). Params: tooth 0..1 / tip 0..1 (cup), star / heart / open (Mom's
  paper star; open = unfolded with a long grey adult tooth), fingers 0..1 (a long grey hand creeping over the mattress edge onto the
  sheet toward the pillow, cubic ease-out, contact shadow), lift 0..1 (pillow corner rises with a tremor, black gap + fingertip glints),
  peek 0..1 (a grey head + eyes + hooked fingers rising over the mattress edge; drawn on a layer and CLIPPED at the edge so the sheet
  folds stay intact), shake. Reuse for any bed / pillow / under-the-bed story.
- New sfx: `paper` (6-9 crinkle bursts = dense micro-click clusters band-passed 1.2-5.5 kHz over a soft 400-1200 Hz rustle, nothing
  above 6 kHz) and `cup_tip` (plastic cup knocked over on wood: hollow 820/1340 Hz knock + short roll + three tiny tooth ticks).

## Kitchen "longest night" scene `solstice` (2026-12-17 00:30 UTC, for the solstice Part 1, Dec 20-21)
- New noir scene `solstice`: kitchen at the end of the longest night, from your chair at the table. Big window over the sink onto a
  black snowy yard (bare trees, fence rail, falling snow, NO moon, NO dawn), counter + sink, the stove on the right whose clock shows
  big green digits (`clock="9:40"`, `ampm="AM"`, colon blinks) = the impossibility readable at phone size in frame 1 (9:40 AM, still
  pitch black). Mom asleep on her folded arms with her red mug (breathes; `head` lifts, `momeyes` opens small human eyes, not glowing
  ones), the one candle on the table (`candle` 0..1 lit, `blown`) = the only warm light, it warms the table + Mom's rim.
  Outside params: `dawn` (a thin grey horizon line that should be there), `eyes` (two pale eyes low in the yard), `near` 0..1 (a tall
  hunched shape crosses to the glass, eyes high, faint cold rim), `hand` 0..1 (a long four-finger grey hand pressed flat on the pane,
  frost blooming round it, clipped to the glass), `shake`. Static layers cached (~0.2-0.8 s/frame). Test sheet:
  projects/_scenes/solstice-test.jpg. Story idea (plan.md): the family keeps one candle lit at the kitchen table until the sun comes
  back on the longest night; the stove clock passes sunrise and it stays dark.

## Bunk-bed scene `bunkbed` + slat knocks + sister's voice (2026-12-17 02:30 UTC, Reel 44 Top Bunk)
- noir scene `bunkbed`: POV from the bottom bunk looking up at your sister's slats (mattress ticking, pine slats with moonlit edges, her
  glow-in-the-dark star stickers pulsing), her front rail with a GO OWLS felt pennant, posts + ladder right, the room beyond (moon window,
  her empty desk, door ajar on the hall light), your quilt in the foreground. Params: knock (N hits, slats jolt on the exact frames of
  the slat3/slat2 sfx via the shot-local clock `_tl`), sag 0..1 (slats bow in a long body shape, ticking bulges dark, it breathes),
  hand 0..1 (long grey arm over the rail, swaying), sis 0..1 (her warm arm with a friendship bracelet, memory), peek 0..1 (upside-down
  head), warm 0..1 (her reading lamp spilling over the rail). Test sheet projects/_scenes/bunkbed-test.jpg.
- SPEED: draw all repeated elements of one pass in ONE shapes()/add_layer() call (each call = a full-canvas PIL layer + float convert +
  blur). bunkbed went 1.1-1.9 s/frame -> 0.4-0.8 s/frame (2.5x) with an identical picture. Apply this to any new scene.
- sfx `slat3` / `slat2` (recorded CC0 Kenney plank knocks, lowpassed through the mattress, +0.15 s then every 0.33 s) and `bunk_sag`
  (creak pitched -7 + soft mattress thump + two spring ticks). Voice kind `sister` (af_bella 0.9, family chain, no pitch shift).

## eyescheck: same-word spellings + clock digits + auto-setup (2026-12-17 03:29 run)
- `SAME` map in engine/eyescheck.py folds spellings whisper writes differently for the same spoken word (grey/gray, okay/ok, goodnight/good night, mum/mom...) on both sides; "A M" / "a.m." / "am" all fold to `am`; a 3-4 digit token whose last two digits are 10-59 and first part 1-12 (whisper's "140" for a spoken "1:40") reads as "one forty". These were false FAILs (Music Box "grey", Paper Star "A M", Top Bunk "140").
- If `eyes` or `whisper-cli` is missing (every fresh container), eyescheck now runs engine/eyes_setup.sh itself (~3-4 min) instead of being skipped.
- Re-check of the backlog with it: Paper Star P1 100% / Top Bunk P1 100% heard as written. CLIP warns on Top Bunk = the GO OWLS pennant prop cut by the camera push (background prop, not text the viewer must read): OK.

## hookvariety: scene + family-member columns (2026-12-17 04:29 UTC)
`engine/hookvariety.py` now prints each story's main scene and the trusted family member (first match of mom/dad/grandma/grandpa/sister/brother in the hook + first two lines), and warns when the last 3 Part 1s centre on the same person. The top 3 rotate person AND place (Dad/tree, Dad/door, Mom/kitchen phone); keep doing that. Run it with every new hook.

## Door-gap scene `doorgap` + flashlight/tap foley + brother's voice (2026-12-17 05:30 UTC, Reel 45 Door Gap)
- `sc_doorgap`: your closed bedroom door from your pillow. Moon shaft from an off-screen left window (one cool source), the hall
  nightlight as a warm line under the door, floorboards running toward you, the brother's yellow sticky note "AT GRANDMA'S - MAX"
  (readable at phone size; sits at y 805-1015 so the hook card never covers it at the 1.3 hook zoom). Params: `blink` N flashes /
  `beam` N (your torch flashing back) on DG_ON = 0.15/0.6/1.05/1.5 s of the shot clock (same times as sfx `flick2`/`flick4`/
  `myflick2`), `torch` steady glow (hook + vote so frame 1 shows the light), `feet`, `dark`, `fingers` (five long grey fingers with
  knuckles + contact shadow), `tap` N (anticipation lift, snap down on DG_TAP = sfx `floor_tap4`), `peek` (eyes at floor level in the
  gap), `hold` (your hand + torch), `clock` (blurred red 1:50 alarm clock, foreground depth). Static layer cached.
- sound.py: `flick2`/`flick4` (clicky plastic switch on+off per flash, muffled through the door), `myflick2` (your own torch, dry and
  close), `floor_tap4` (CC0 Kenney plank knocks pitched +5 st and high-passed + a 3.2 kHz nail tick), `nail_scrape` (gritty 0.8-3.5 kHz
  drag swelling over ~1 s).
- voice.py: kind `brother` = af_sky at 0.95, thin close chain, no pitch shift (Kokoro has no boy voice).
- check_animation counts each flashlight burst as a "cut" (37 cuts / avg 1.14 s): expected for this scene, not a pace problem.

## sfx `frost_spread` + `candle_gutter`; Longest Night prepped (2026-12-17 06:29 UTC)
- `frost_spread`: palm pressed on a freezing pane (soft 180-600 Hz press + faint 2.9 kHz glass ring) then ~1.4-2.2 s of crystal
  crackles that bunch up at the start and thin out, band-passed 1.8-5.2 kHz AND low-passed 5 kHz (the order-2 bandpass alone leaked
  faint energy to 12 kHz on the spectrogram). `candle_gutter`: three soft breathy flame puffs (300-1800 Hz, low-passed 2.2 kHz) + a tiny
  wax spit tick ~1.05 s in; quiet, for the near-silence before a reveal. Both measured with sound.report: ok, no QUIET.
- Story `SOLSTICE` (slug 46-longest-night) is in STORIES with score, stills and voice check done (projects/46-longest-night-part1/),
  caption captions/46-longest-night-part1.txt (detect 83.3 PASS, caption READY). Render it with ONLY=46-longest-night when the
  backlog drops below 2; post Dec 20-21. Hook cam cx is 0.62 so the stove clock's "AM" stays in frame at zoom 1.3.

## queuesync: Reels posted outside the pipeline (2026-12-17 07:29 run)
`python3 engine/queuesync.py [--yt-ids id1,id2]` cross-checks videos/*.mp4 against youtube_queue.md and log.md: MISSING = posted on Instagram but no queue row (catches user-approved posts from other chats, like the Only Dad Knows series), UNTRACK = a file nothing logged, ok = pending backlog. Exit 1 when something needs a row. First run found 6 gaps (ODK #1 P1-P3, #2, #3, the private compilation); rows added. Run it every run before the YouTube upload step.

## hookvariety: only-knows fix + watch-by-formula (2026-12-17 08:30)
- The only-knows regex used a fixed verb list, so "Only Dad hangs the stockings" and "Only you and Mom keep this candle lit" counted as "other" and the streak check missed them. Any "Only <who> <verb>" opener now counts.
- New workshop/holds.csv (slug, part, IG views, IG average watch s). hookvariety prints mean IG average watch per hook formula from it. Update the rows with each stats pull. As of 17 Dec: other (Secret Knock) 19.5 s, only-knows 16.2, dont-asleep-but 15.1, dont-other 13.8, timestamp 11.2 (weakest: avoid timestamp openers).
- Current Part 1 streak = 2x only-knows (Longest Night, ODK3 stocking): the next fresh Part 1 must use a different formula.

## hookvariety: watch % of Reel length (2026-12-17 09:30)
- holds() now divides each IG average watch by the Reel's real length (ffprobe of videos/<slug>-part<N>.mp4) and ranks formulas by watch %, since seconds alone reward longer Reels. 17 Dec: other (Secret Knock) 56.7 %, only-knows 37.6 %, dont-asleep-but 36.3 %, dont-other 30.3 %, timestamp 27.8 %. ODK3 (33 s) got 182 views in its first 2 h, the best early start of the 16-17 Dec posts: keep new Reels near 33-40 s.

### queuesync --due (2026-12-17)
`python3 engine/queuesync.py --due` also prints the newest Instagram REEL line in log.md (pipeline posts and user-approved posts), minutes since it, and DUE / "not due (next at HH:MM UTC)" for the 170-minute cadence. Run it right before any post so overlapping runs agree.

## Snowplow bedroom scene `plowtuck` + sfx `pat3` / `plow_pass` (2026-12-17 11:30 UTC, for Reel 47 Three Pats)
POV down the bed at your feet: quilt (tight 0..1 draws the edges in + tension folds), footboard, dresser, door ajar on the warm hall
(warm/dad = Dad in the doorway with reflective jacket stripes), snowy street window with a street lamp (the one cool source).
Params: beacon (orange plow light band sweeping the room ~1.3 Hz), plow 0..1 (truck with cab light, headlights, beacon and blade
spray crossing the window, clipped to the glass; use [0.1, 0.75] so it stays in frame), hand + grey (0 = Dad's glove with orange cuff,
1 = long grey 4-knuckle fingers), pat N (lift with eased anticipation, snaps down on PT_PAT = pat3 hits 0.25/0.65/1.05 s), near
(tall thing rises behind the footboard, hunched over the bed, outline against the window, rim light, eyes), creep (hand slides toward
the camera), clock + time. sfx `pat3` = CC0 Kenney impactSoft pitched down, muffled, capped at 3.2 kHz (first spectrogram hit 9 kHz);
`plow_pass` = diesel harmonics of ~34 Hz (phone-audible 100-600 Hz) + blade grit, swell/fade, low-passed through glass. Both measured
with sound.report: ok, no QUIET / PHONE-INAUDIBLE.

## plowtuck creature = one continuous rim-lit silhouette (2026-12-17 12:30 UTC, Reel 47 Three Pats)
The tall thing in `_pt_thing` was built from separate parts (ellipse shoulders, polygon torso, a PIL line neck, a head ellipse) and
read in the stills as a dark capsule with a small head floating on a stick. New `_pt_tube()` sweeps tapering discs along bezier
spines, so hips -> long curved back -> high hump -> thin neck curving down -> head is ONE shape, plus bony shoulders and a long arm
to the quilt. It is backlit by the window: the same silhouette is drawn 6 px bigger as an additive cool halo first, the dark body
over it, so a rim runs round the whole outline and reads at phone size even over the dark wall. Halo alpha is tied to the body
alpha (no ghost outline while it fades). `_pt_tube` is reusable for any limb/creature in other scenes. Known weak spot left:
`_pt_hand` palm is a rounded rectangle (reads blocky in close-ups) -> next.

### plowtuck Dad (2026-12-17 14:29)
`_pt_dad` no longer calls person(): Dad is one continuous silhouette of swept discs (`_pt_tube`) with a padded jacket, beanie, collar, gloves, boots, one hand on the door frame and slow breathing, drawn over a warm amber halo (alpha 0.42, grow 4, blur 3) so the hall light rims him. Same technique as the plowtuck creature. person() is still the old stick-polygon figure everywhere else: next step is a shared tube-based person helper.

## Hearth thing `_hh_thing` + `pen_scratch` foley (2026-12-17 15:30 UTC, Santa's Note #48)
- noir `sc_hearth` firebox figure rebuilt: the old ellipse + trapezoid + two stick legs is now `_hh_thing`, one continuous silhouette
  from `_pt_tube` swept discs (knees jammed up above its shoulders, head peering between them, arms round the shins, long fingers
  hooked over the brick edge), lit only by the embers at its feet (orange halo drawn first and shifted down = uplight rim). New param
  unfold 0..1 (smoothstep): the head drops forward out of the firebox and the right arm reaches across the hearthstone toward the
  coffee table. figure / feyes unchanged.
- sound.py sfx `pen_scratch` (dur = length, min 1.2 s): ballpoint strokes of 60-220 ms, friction noise band-passed 1.5-4.5 kHz with a
  6th-order low-pass at 4.5 kHz, level wobbling at the letter rate (7-11 Hz), a soft 180-500 Hz table thump per stroke, word gaps.
  Spectrogram = separate streaks under ~6 kHz, no hiss block; report -12.7 dB peak / -24.2 dB RMS = ok. Reusable for any writing beat.

## Ice-fishing shanty scene `shanty` (Reel 49 Flag's Up, 2026-12-17)
- New noir scene `shanty`: Grandpa's ice-fishing shack at night. One warm motivated source (propane lantern on the roof beam, flicker
  `_sh_flicker`), cold frosted window, plywood planks, cot with Grandpa asleep (earflap cap, lantern-lit face + white beard, plaid
  blanket, snore breathing), cold stove ember, the ice hole (slush ring, rim, black water with the lantern reflection + ripple rings),
  a jig rod with a brass bell on the tip, foreground tackle box + stool edge. Static layers CACHED (`_sh_static`).
  Params: gpa, bell (tip shake + glint), tight (line taut, tip bends to the water), eyes (pale eyes under the water), rise (a long grey
  arm comes up out of the hole like a spider's leg, elbow out left, hand gripping the near rim with fanned fingers), tap N (finger taps at
  SH_TAP 0.30/0.75 s = sfx tap_ice), lamp, ripple. film2 SCENE_AMB shanty = `ice`.
- New sfx: `tipbell` (small rod bell, modal 3.1 kHz, 6-9 jingles), `tap_ice` (CC0 Kenney impactPlank pitched up +5 st + wet tick, at the
  SH_TAP hits), `line_pull` (reel drag ratchet speeding up 9 -> 30 clicks/s, 2-4.2 kHz ticks + faint spool hum).

## Shanty arm shading + eyescheck possessives (2026-12-17 17:29 UTC)
- noir `_sh_hand` (shanty scene, Flag's Up): the grey arm was one flat grey fill. It now gets form shading from the lantern above: a darker
  underside band (discs offset down, shift + radius < r so they stay inside the silhouette), a lit top band, lighter knuckle bumps on
  each finger joint and a lit elbow point. Reads as a rounded bony limb at phone size instead of a cut-out. Same trick works for any
  `_pt_tube` limb: under = discs (x, y + 0.3r, 0.6r) dark; top = discs (x, y - 0.38r, 0.42r) light, both blurred ~4 px.
- eyescheck.norm: possessive "'s" now compares equal to plural "s" ("flag's" vs whisper's "flags" was a false FAIL).
- Real catch from eyescheck: "or wake Grandpa?" was heard as "wait Grandpa" (k swallowed by the following g). Vote words must not sit
  in a k+g / t+d style cluster: "wake up Grandpa" fixes it. Check vote lines first when eyescheck flags a word.

## Keep box (2026-12-17 18:29 UTC)
- film2 shot key `keep=(x0, y0, x1, y1)` in scene pixels (noir CW 900 x CH 1600): the camera slides just enough that this box stays fully
  in frame through every auto-cut detail beat (x1.42 zoom + 8% side shift in the first 15 s), punch-in and shake. Ignored if wider than the view.
- Why: eyescheck CLIP on Longest Night: the stove clock's "AM" was cut off on the hook + loop detail beats (in-world proof text cropped
  = looks sloppy). Use `keep` on any shot whose proof is readable in-world text (clocks, caller ID, tags, notes) near a frame edge.

## Living-room lock-check scene `lockup` + knob_rattle2 (2026-12-17 19:40 UTC, Reel 50)
Scene `lockup`: the living room at night from the far end of the couch. Params mom, rattle, rattle_back, bolt, hallfig, hand,
figure, look, eyes, lamp (docstring in noir.sc_lockup). Staging lesson: frame 1 must hold the sleeping parent AND the impossible
thing at hook zoom 1.3 - with Mom's head at the left end of the couch and the knob at the right, no 1.3 framing held both and
the hand ended up under the card. Put the parent's face directly under the impossible thing (here: head at the right end, under
the front door; knob lowered to y 900) and check with hookframe before writing anything else. sfx `knob_rattle2` = two tries at
noir.LU_RATTLE (0.30 / 0.62 s on the shot clock), 4 recorded CC0 metal clicks each + a low door-in-frame thunk.

## Faster opening (2026-12-17 20:20 UTC)
film2 auto-cut: shots that start in the first 15 s split into 1.5 s beats (from 1.9 s long); later shots keep 2.2 s beats (from 2.6 s).
Why: eyescheck PACE on Locked Up Tight measured 24 cuts/min in the first 15 s vs 32/min after - the opposite of what retention
needs (our average watch is 10-15 s, so the first 15 s IS the video for most viewers). Check: eyescheck PACE line must be gone.

## Guest room scene + single-knock foley (Reel 51 Hearing Aids, 2026-12-17 21:45 UTC)
- noir `guestroom`: Grandma's guest room from the pillow. One warm key (mushroom night-light on the nightstand), moon through lace
  = cool fill on the window/radiator only. Cuckoo clock with hands at 3:12 (GR_CLOCK, pendulum on a 1.6 s sine), framed photo on the
  shared wall that jolts once at GR_KNOCK (exp settle + dust), glass with two beige hearing aids (GR_CUP; `take` lifts one out with
  the fingertip), dark slot between bed and nightstand (GR_SLOT) where pale `eyes` sit and the grey `reach` arm comes up
  (_pt_tube, warm rim on the lit side, shaded far side, knuckles). `under` jolts the floor in the slot.
- sound: `knock_wall` (CC0 Kenney plank knock low-passed at 900 Hz = through plaster, + 110 Hz body) and `knock_under` (same knock
  -3 semitones, low-pass 1.6 kHz, 180 Hz floor resonance), both ONE knock at +0.30 s to match GR_KNOCK; `aid_take` (CC0 light glass
  hit +4 st, high-passed, + faint 2.9 kHz rim ring) at +0.35 s. The old `knock` sfx is the 5-hit secret knock: don't use it for a single knock.

### Keep warn (2026-12-17 23:40)
film2.keep_warn() runs inside plan() (so stills.py, DRY run.py and real renders all print it): any shot whose `keep` box is wider
or taller than its tightest base framing (max of cam zoom, before auto-cut detail beats) prints `KEEP WARN shot i ... max zoom`.
Before, such a box was silently ignored: ODK3 Part 2 said "Five." over a frame showing four stockings. Count/proof beats (the
number the narrator says must be visible) should carry a keep box and a cam zoom at or under the printed max.

## Hook sentence count (2026-12-18 00:40 UTC)
`engine/hookvariety.py "<hook>"` now also counts spoken sentences (each `.` `?` `!` = a full stop the narrator pauses on; `...` doesn't count) and exits 2 on 3+. The holds table now ranks by sentence count too. Why: our two 3-sentence Part 1 hooks (Flag's Up 10.3 s, Locked Up Tight 6.1 s avg watch, our worst) held far below the 2-sentence ones (mean 14.4 s, n=16). Each full stop is a pause inside the first 2 s, where viewers swipe. Merge a timestamp into the sentence ("At 3:12, Grandma can't hear without these. So who answered you?" instead of "3:12 AM. Grandma ... . Something ...").

## Back-yard snow-angel scene `angelyard` + snow_swish + wake icon (Reel 52 Snow Angels, 2026-12-18 01:50 UTC)
- noir `angelyard`: the back yard through a frosted sliding glass door from behind Dad's recliner. Eave floodlight = the yard key
  (cool cone + pool), low warm table lamp = rim on the back of Dad's head (snore bob 3.2 s), cocoa mug with steam, blinds stack at
  the left edge, frost noise cached from the glass corners, snow particles only inside the glass. Snow angels are perspective
  imprints (`_ay_angel`: hollow in shadow + crisp inner edge + lit far wall); params third / fourth / stir / lying / sweep / sit / eyes.
  Anything drawn in the yard is clipped at the door frame (rows below the glass restored from the cache), so nothing spills into the room.
- Staging lesson (again): frame 1 is the BASE hook zoom; at cam 1.3 the view is ~690 px wide, so the parent (x 232) and the impossible
  thing must sit within ~600 px of each other: the third angel moved from x 655 to 610 to hold both (hookframe 3 passes).
- sound `snow_swish`: arms sweeping a snow angel = band-passed brush swell (500-2500 Hz) + CC0 snow footstep pitched -4 st, every 0.7 s.
- film2 vote icon `wake` (ring + 8 rays): "wake"/WAKE MOM choices used to fall through to the default triangle (Santa's Note too).

## DRY runs print KEEP WARN (2026-12-18 02:40 UTC)
`DRY=1 ONLY=<slug> python3 engine/run.py out` now calls film2.keep_warn() for noir stories. Before, DRY exited before plan(), so a keep box
that couldn't fit only showed up 15 minutes into a real render (stills.py doesn't call plan() either). Checked: Hearing Aids, Longest
Night and Snow Angels print no KEEP WARN.

## Peak-position + camera-carry lint (2026-12-18 03:40 UTC)
run.py (also DRY) now warns: (a) `peak (flash shot N) lands at X% of the narration` when more than ~68% of the narrated words come
before the first flash shot (research rule: peak by ~60%; Hearing Aids 76%, Longest Night 78%, Snow Angels 75%, Locked Up Tight 73%) -
cut setup lines or move the flash earlier on NEW stories; (b) `shots i->j: camera carries on` when two back-to-back shots in the same
scene start where the last one ended (same zoom +/-0.12, same centre +/-0.05), i.e. no new picture arrives with the new line. Both are
warnings, not stops: a continuous push can be the point.

## Twin-beds scene (2026-12-18 04:50 UTC, Reel 53 Three Squeezes)
`noir.sc_twinbeds`: your room from your pillow across the arm's-length gap to your twin's empty bed. Key = crescent-moon night-light on
the nightstand (amber pool on the rug, rims on both arms and quilt edges); snowy window over her headboard as fill; plush rabbit on her
pillow; your flannel-sleeved arm hangs into the gap. Params: reach (grey arm slides out of the dark slot under HER bed, eased; it is
drawn opaque early and grows, not fades), grip (fingers wrap yours), sq (three sin^3 squeeze pulses then a hold, your fingertips blanch),
eyes (pale eyes in the slot), lump (her flat quilt takes a slow breath), pull (your hand tugged toward her bed), lamp. The arm root
sinks into the slot via a horizontal darkness ramp with a soft lip, so it never shows an end cap. SCENE_AMB twinbeds = bedroom.

## holdsync: holds.csv from the stats pull (2026-12-18 05:40 UTC)
- `python3 engine/holdsync.py <saved windsor instagram json> [--min-age-h 12] [--write]` matches each post's caption line 1 to captions/<slug>-partK.txt line 1 and updates/adds holds.csv rows (views, avg watch s, as_of). Skips posts younger than 12 h (not settled) and REJECTS a watch time longer than the Reel (Windsor cache glitch: ODK3 P2 showed 279,784 ms on a 41 s Reel). Prints % of Reel length. Replaces the hand-edited holds.csv refresh; run it with every stats pull, then hookvariety reads the fresh means. First run added 6 Part 2 rows (Two Honks P2 5.2 s = 16%, worst; Sleepover P2 39%, Top Bunk 38%, best).

### ONLY slug guard (2026-12-18 06:40 UTC)
`ONLY=<slug>` must be the story's exact slug (e.g. `52-snow-angels`, not `snow-angels-part1`). Before, a wrong slug matched nothing and run.py exited 0 with no output, which looks like a clean DRY voice check. Now run.py stops with exit 3 and prints the nearest slugs.

## Keep margin + caption-safe keep box (2026-12-18 08:29 UTC)
film2 `keep=(x0,y0,x1,y1)` now pads the box by 4% of the view (OCR'd text no longer lands on the frame edge) and, on narrated shots,
slides the view so the box ends above the caption band (CAP_Y - 110 output px), so captions never sit on a clock/sign the viewer must
read. Put `keep=` on EVERY shot whose readable prop (clock, sign, phone screen) must stay whole, not just the hook. Longest Night:
eyescheck CLIP warnings 4 -> 0.

## Seasonal voice pass + 3rd-person heteronyms (2026-12-18 09:40 UTC)
- Swept ~70 Christmas / New Year's Eve words through voice.transcript: "Santa", "Santas" and "Lang" (Auld Lang Syne) were spelled out letter by letter (S-A-N-T-A). Added to EXTRA globally (Santa's Note had a per-story pron for "santa's" only; any other Santa line would have tripped run.py's spell-out stop).
- "tears" / "winds" as 3rd-person verbs ("she tears the paper", "Dad winds the clock") were read as the nouns (teers / wind). voice._word now picks the verb reading after a subject/aux or before an object word (VERB_S_NEXT), unless a determiner/adjective precedes (NOUN_S_PREV). voice_test.py 20/20 (2 new cases).
- Santa's Note #48 trimmed 74 -> 62 words (dropped "Loopy handwriting..." and "Tonight she fell asleep at ten." - the hook already says Mom's asleep; the cookie-bite beat moved after the flash as the aftershock). DRY lint clean: no late-peak warning (was 78%).

## Tent scene `tent` + `zip3` foley + hookframe frame-1 fix (2026-12-18 10:50 UTC, Reel 54 Three Zips)
- `tent`: inside an orange dome tent in the snowy back yard, from your sleeping bag. One motivated key = a lantern hung from the apex
  (sways, its warm pool moves on the fabric); moonlight exists only through the zipper slit and as a shadow on the right wall.
  Params: open 0..1 (zipper slit opens from the top, flap edges rim-lit), tug (three short jerks of the pull tab per 1.6 s),
  eyes, fingers (long grey tapered fingers come through the slit and hook round the flap, knuckles + underside shade), shadow
  (a tall thin figure's shadow, head cut off by the apex = taller than the tent), lamp, sway. Dad asleep lower left (red beanie,
  breathing bag, breath vapour). Ripstop grid + wrinkles = texture. SCENE_AMB tent = winterwin.
- sound `zip3`: Dad's ritual, three SHORT zipper tugs (14 teeth clicks each, 0.42 s apart, band-limited for phones, tab tick at
  the end of each); `zip` stays the long slow pull.
- hookframe.py BUG FIXED: it built a one-segment list, so the hook was also P[-1] and film2's LOOP-SAFE rule (last shot: first
  beat = detail) made it measure the 1.42x detail beat, not the real wide frame 1. Since 2026-12-17 23:50 every hookframe number
  (card/below) was measured on the wrong framing. Now a trailing segment is appended for the hook and clean frames.

### Woodstove scene (2026-12-18, Reel 55)
`woodstove` = Grandpa's log cabin from the couch. Params: door (0..1 swing on the left hinge), fire (flame intensity, x irregular flicker), thing (kneeling figure 0..1), arm (reach into the firebox), log (1 = holding a log), turn (head turn -> eyes). The firelight pool grows with the door; Grandpa's empty rocking chair + red cap sit left (good "he's away" proof framing at cam x ~0.17). Sound `stove_log` = CC0 latch + hinge + wood thump + flame breath; SCENE_AMB woodstove = fire. Hook lesson: hookscore ADDRESS drops to 35 without "you/your" (62.6 -> 84.4 just by "Only YOUR grandpa").

## Twinbeds sit-up `sit` (2026-12-18 12:40 UTC, Reel 53 Three Squeezes Part 2)
`twinbeds` param `sit` 0..1: something sits up under the twin's flat quilt (cubic ease-out rise with a small settle, leans toward your bed, slow breath). Built as a mask from a sampled bell curve (head -> sloped shoulders -> quilt pooling on the bed), filled with the quilt colour shaded by a cached pixel grid (lit from the window above-right, falling into shadow toward the bed and your side), stitch folds, cold window rim + warm night-light rim, contact shadow. Lesson: noir canvases are 0..1 floats; a 0..255 colour blows the shape pure white (stills caught it). Lesson 2: end-card vote buttons shrink long labels to unreadable; keep each choice to ~1-2 short words (SCREAM, not SCREAM FOR MOM). Lesson 3: whisper hears "scream for" as "screamed" - end the line on the vote word.

## Blanket-fort scene `fort` + cloth relief + fort_tap / monitor_cough (2026-12-18 13:40 UTC, Reel 56 Password)
`fort` = inside a Christmas-break blanket fort from your pillow. Params: lights 1..0 (fairy bulbs die from the face outward; the whole
frame dims with them), tap (two knuckle dents at noir.FT_TAP 0.30/0.62 s = sfx fort_tap), press 0..1 (a face pushing into the blanket
from outside), mouth 0..1, fingers 0..1 (a long hand spread flat on the cloth, low left, clear of the face), mon 0..1 (monitor LEDs jump
= sfx monitor_cough), shadow 0..1. NEW TECHNIQUE, reusable: things on the far side of cloth are drawn as a HEIGHT FIELD (gaussian blobs
at half res) and shaded from the key light (`_ft_relief`: faces turned up get a neutral-warm lift, faces turned down/sockets sink into
shadow, Laplacian darkening where the cloth stretches). First pass multiplied the red plaid and blew highlights orange -> now additive
neutral highlights + multiplicative shadows only. Stills lesson: the hook card sits over the top third, so the face had to move down
(FT_FACE y 660 -> 800) to keep the eyes readable in frame 1. Bulb bodies are drawn in one PIL layer (37 layers made a frame 1.1 s).

## hookvariety HOLD CHECK (2026-12-18 14:40 UTC)
`python3 engine/hookvariety.py` now ends with a HOLD CHECK: every recent story whose videos/<slug>-partN.mp4 is not yet in
youtube_queue.md (= prepped/rendered, not posted) is compared with the best PROVEN hook formula (n >= 3 in holds.csv; the
catch-all 'other' never counts as best). A gap of 5+ points of avg-watch % prints WEAK HOLD with the formula to try. Untested
formulas (n < 3) print "fine as a test". Run holdsync first so the means are fresh. First result: One More Log (#55, only-knows
29.8 %) flagged vs dont-asleep-but 36.3 %. Kept for now: the honest dont-asleep-but version ("Grandpa's asleep") would contradict
the empty-chair proof in frame 1, and the "Don't open the stove..." alternates (93.8 hookscore) classify as dont-other (28.3 %, worse).

## Woodstove wall shadow `wshadow` (2026-12-18 15:40 UTC, Reel 55 One More Log)
- sc_woodstove now throws the thing's firelight SHADOW up the log wall behind it: its own silhouette mask scaled 1.55x about a
  low point by its hip (the fire is low and close), breathing with the flame clock, blurred 9 px, limited to the wall right of
  the stovepipe, mostly kept off the window glass. Param `wshadow` (default 1, scales with `thing`). DEPTH + LIGHT cue: the
  shadow towers to the ceiling while the thing kneels. Reusable pattern for any low-light scene: draw the figure into an L mask,
  warpAffine about the light's floor point, multiply the wall.

## Fireburst roar, bow/console heteronyms, eyescheck "3am" (2026-12-18 16:50 UTC)
- sound.py `fireburst` was a 5-tap average of white noise: a 2.5 s bright hiss block up to 12 kHz on the One More Log spectrogram. Now a
  band-limited roar (cascaded box filters, ~150-900 Hz body, eased attack) plus sparse short wood crackles. Same name, same call sites.
  Watch for: a variable named `n` inside build() shadows the sample count used by add() (first try crashed on that).
- voice.py: "bowed his head / it bowed low" = bˈWd (was bow-tie bˈOd); "console her / tried to console" = kənsˈOl (was the noun).
  Nouns ("the console", "bowed legs", "the bows on the gifts") unchanged.
- eyescheck.norm splits whisper's glued "3am"/"1:40am" into number + am (false FAIL on "three AM").

## "read" after aux + subject (2026-12-18 17:45 UTC)
- voice.py now passes the word two back (`_PREV2`, set in phonemize) to heteronym rules. "read" right after a subject/object that follows
  an auxiliary or causative ("Will you read it?", "Did Mom read the note?", "Let her read it", "make you read") = present rˈid (was the
  past rˈɛd because the subject sat right before it). Plain past ("Mom read the note out loud") unchanged. 3 cases added to voice_test.py
  (23/23 pass); voice_audit clean. Santa's Note #48 DRY re-read: 10 lines / 62 words / ~34.6 s, all words right.

## Fort fingers as cloth relief (2026-12-18 18:40 UTC, Reel 56 Password)
- `_ft_height` fingers were 14 summed 16 px blobs per finger: overlaps stacked the height ~3x, the gradient clipped the shade to black and
  the hand read as four black sticks drawn ON the blanket. Now each finger is one soft ridge (np.maximum of tapering 24->17 px blobs,
  amplitude 0.30 with a knuckle bump at 45%, tip eased down so it melts into the cloth), palm merged the same way. Reads as a hand
  pressing through the wool from outside, like the face. Same params; stills hookframe unchanged (card 0.23 / below 0.40 / loop 0.069).
  Lesson for any relief/height-field scene: combine overlapping shapes with max, not sum.

## Fort ambience bed + eyescheck homophones (2026-12-18 19:50 UTC, Reel 56 Password)
- sound.py bed `fort` (SCENE_AMB "fort" -> "fort", was "house"): inside a blanket fort the house is muffled, so the fridge hum is
  quieter and low-passed, the wall-clock tick is gone, and what's close is the fairy-light plug buzz (240/360/480 Hz, slowly beating,
  phone-audible), the air in the fort (200-700 Hz breath swelling every ~4.1 s) and the odd cloth shift (0.4 s, 900-3,000 Hz).
  Nothing above ~3.5 kHz. Password sound.report: clipping 0, hush -28.8 dB before the sting, no QUIET/PHONE-INAUDIBLE.
- eyescheck.py WORDS: a replaced word whose phonemes (voice.phonemize, stress marks stripped) match the script is skipped. Whisper
  spelled the narrator's "cocoa" as "coco" (both kˈOkˌO) = a false FAIL; any homophone now passes without a SAME entry.
- Lesson: a sentence-initial "A" (ɐ) on a flash shot is masked by the sting; whisper heard "Her face" (wrong meaning). Start the
  flash line with a stressed word ("Then a face ...", "Something ...") so the article sits mid-sentence.

### Tent Part 2 params (2026-12-18 20:40 UTC)
`tent` gains `bag` (Dad's sleeping-bag seam unzips from the inside, right->left, black gap + glinting pull, smoothstep), `bagfingers` (four long grey fingers ease out of the seam and curl down over the bag, lantern rim + knuckles, smooth underside shade - the dotted tb[::3] shade read as tentacle spots), `dadeyes` (shut-eye arcs crossfade to pale almond eyes with pinprick pupils + cold glint) and `still` (snoring stops: mouth closes, no breath vapour). Framing: Dad's face + seam hold at cam (0.36, 0.72) zoom 1.3 under the hook card.

## Names lint: unknown scenes / sfx (2026-12-18 21:40 UTC)
run.py now checks every noir story's scene names against noir.SCENES and every sfx name against the names sound.py's effects bus dispatches on (`name == "x"` / `name in (...)`). DRY prints a LINT (once per missing scene); a full render STOPs on a missing scene before spending ~10 min. Why: a typo'd sfx used to play nothing silently, and a not-yet-built scene only crashed mid-render. Prepped #57 Night Train uses `train` (to build) and shows the lint.

### Train scene + train ambience (2026-12-18 22:50 UTC)
- noir `train` (sc_train): params shadow (0.3 normal person .. 1 too tall), knuckle (taps tap tap... tap on a 2 s cycle), dad (1 asleep / 0 empty bunk), handle (0..1 with a hold at 40-60%), lamp. Lesson: a silhouette that grows WIDER just turns a lit panel black and stops reading; grow it TALLER (head out of frame on a long neck) and keep lit frost on both sides.
- sound.py `train` bed; the rail-joint clack runs on 1.1 s = noir.TR_JOINT, the same clock as the picture's bump, so the sound lands on the jolt.

### Glass knock on the train door, shot-clock taps (2026-12-19 00:40 UTC, Reel 57 Night Train)
- noir `train` knuckle taps now run on the SHOT clock (`P["_tl"]`) at noir.TR_TAP (0.10 / 0.38 / 1.05 s in every TR_TAP_CYCLE 2.0 s); before they ran on the global clock, so no sound could be placed on them.
- sound.py `knock_glass`: Dad's tap tap... tap on the frosted door glass at TR_TAP + 0.11 s (fist contact), repeating for the whole shot like the picture. Each tap = CC0 Kenney light glass impact pitched down 2 st + low-passed 3.2 kHz, a CC0 plank thock low-passed 1.4 kHz, and a 160 Hz door-leaf thump; third tap a little harder. Measured over the `train` bed: taps -4..-6 dB peak vs -15 dB between, centroid ~935 Hz (phone band), report ok, spectrogram = glass partials 1-2 kHz, no hiss block. The generic `knock` (5 synthetic wood knocks, own rhythm) was wrong for this ritual.
- Night Train story: knock -> knock_glass (shots 1, 3, 5), `latch` on the handle shot (score asked for it), flash line "A shadow..." -> "Now a shadow..." (sentence-initial "A" gets masked by the sting).

## Vote lint (2026-12-19 01:40 UTC)
run.py now reads captions/<slug>-part<N>.txt line 1 ("Comment one word: X or Y.") and LINTs when either option's words are not in the spoken last line, or when line 1 has another shape; DRY also LINTs when no caption exists yet. Why: comment tallies decide Part 2s, and a caption offering different words than the narrator splits the votes. All current stories pass.

## Clock lint + DRY-all fix (2026-12-19 02:40 UTC)
- run.py: when a line SAYS a time ("At nine forty", "at two thirty", "9:40") and the shot draws a clock (p=dict(clock="H:MM")), the two must match, else `LINT: shot N says X but its clock shows Y`. Tested with a forced mismatch (caught); 0 mismatches in the 65 existing stories.
- run.py: the jump-cut lint crashed on keyframed cams (a list inside cam), which aborted a full `DRY=1` pass after 20 stories. Now it skips non-numeric cams; `LINT_OK=1 VOICE_OK=1 DRY=1 python3 engine/run.py out` walks all 65 stories.

## stills.py picks the right Part (2026-12-19 03:40 UTC)
Without PART, stills.py silently used the first story with that slug (Part 1), so `stills.py 54-three-zips projects/54-three-zips-part3` drew Part 1 shots. Now PART falls back to the `-partN` at the end of the outdir, and a slug with several parts and neither STOPs with the list of parts.

## teaser.py auto defaults (2026-12-19 04:29)
`python3 engine/teaser.py videos/NN.mp4 stories/NN-teaser.mp4` now needs no flags: --secs defaults to 55% of the Reel (max 24 s, so the Story stops before the ~60% peak beat) and --sub defaults to the caption's vote ("X OR Y?") read from captions/<same name>.txt. Pass --secs/--sub to override.

## holdsync DUE CHECK (2026-12-19 05:40 UTC)
holdsync.py now ends with a DUE CHECK: median views of the last 10 posts, every post at >= 2x that median, and whether its next Part already exists in captions/ or videos/ ("DUE" when neither does; "(early)" when the post is under 6 h old). Applies the 2x-median Part 2 rule from the run prompt automatically instead of by eye. Non-story posts (no caption match, e.g. the compilation promo) count toward the median but are never flagged. Feed it a full 14-day media pull with media_caption.

## Tent: real Dad awake + shh (2026-12-19 06:40 UTC, Three Zips P4 prep)
- sc_tent/_tz_dad new params: `dadawake` 0..1 (lids open eased; normal white eyes + brown irises + worried brows, distinct from P2's pale `dadeyes`), `dadlook` -1 (wall/outside) .. +1 (you), keyframeable; `shh` 0..1 (gloved hand rises from the bag, index finger across the lips, solid once moving). Lets a story show the REAL parent awake and scared, not only asleep or replaced.

## slot.py (2026-12-19 07:40 UTC)
`python3 engine/slot.py log.md` reads the "| Instagram | REEL/STORY |" log lines and prints minutes since the last Reel (DUE at 170+, else the next slot time) and whether the current Story window (04:00 / 18:00 UTC) is still open. Run it at the start of every run instead of counting by hand.

## Soft shot-change dip (2026-12-19 08:50 UTC)
film2.py's dip between shots used to start at pure black for 0.07 s (about one frame at 30 fps), so check_animation flagged a single dark frame ("flash") on shot changes (Three Zips P4 f226). Now 0.12 s, eased, bottoming at 30% brightness: reads as a cut, never a blink. Re-render of Three Zips P4: FLASHES none. Also run.py's "Did you mean" now lists `ONLY=<slug> PART=<n>` once each.

## slot.py BACKLOG (2026-12-19 09:40 UTC)
slot.py now also reads the newest "Pending Instagram" log line and prints each backlog video with file size, whether captions/<name>.txt exists, and HELD/SHELVED marks, then whether the 2-Reel backlog cap is reached (improve vs room to render). Posting runs: post the first entry that is file ok + caption ok and not HELD/SHELVED.

## Hairbrush scene + brush sfx (2026-12-19 10:50 UTC, Reel 58)
`hairbrush` = from your pillow, facing Mom asleep on top of your covers with her wooden paddle brush in her hand (one warm lamp behind her, right; window upper left). Params: stroke (0..1: your hair in the bottom-left foreground is dragged back by nobody, 3 eased strokes per 2.6 s cycle, matching sfx `brush`), fingers (long grey fingers comb in from the left edge, ease-out), refl (the dark window becomes a mirror: a long pale face leaning over YOUR shoulder, glowing eyes, thin smile), still (Mom stops breathing), lamp. HB_KEEP in stories.py = hair + brush; hookframe passes at (120, 940, 640, 1200) (a taller keep box got pushed down by the caption-safe rule and left the card over the pillow).
sfx `brush` = three band-limited bristle strokes (1.2-5.5 kHz, sin^1.6 swell, single bristles catching) 0.75 s apart + two CC0 impactWood_light taps at +2.35 s (synth fallback). Band-limited like zip3 so it reads on phones with no hiss block. SCENE_AMB hairbrush = bedroom.
Lesson: particles() only works on full-size canvases (it clips with CW/CH): for snow inside a window, draw on a copy and paste the window rect back.
- Voice lesson (Hairbrush first render): kokoro softens a word-final stop on a short word before a pause: "tap. Tap." was heard as "tab tab" (eyescheck FAIL) although the phonemes were right. Put the stop in a cluster ("Two taps... behind me.") instead of adding a SAME fold, which would hide real mistakes.

## slot.py skips posted backlog items (2026-12-19 11:29 run)
- BACKLOG now ignores videos that already have an `| Instagram | REEL |` line in log.md (it listed the posted Three Zips P4 as pending when a run ended before writing its summary), and the video regex uses a lookahead so two videos close together on the Pending line are both found (Longest Night #46 was being missed).

## Radiator scene + pipetap sfx (2026-12-19 12:29 run, Reel 59)
`radiator` = old apartment living room from the couch: sodium streetlight through the window (the one light), cream cast-iron radiator under it, riser pipe up the left wall, Mom asleep in her armchair (right) with a spoon in her hanging hand. Params: tap (0..1), src (0 floor/basement .. 1 radiator: where the tap "ping" ring + dust appear on the riser; radiator shakes on near taps), fingers (bony grey fingers over the radiator top), face (flat face on the floor under it), still, steam, lamp. Taps are drawn from the shot-local clock `_tl` (hits at 0.02 / 0.32 s, every 2.4 s) so they land exactly on the sound. Sound `pipetap` = CC0 metalClick + inharmonic cast-iron ring (380/1040/2030/3350 Hz) + band-limited strike, two hits 0.30 s apart; `pipetap_far` low-passed ~900 Hz + riser echo (heard from the basement); `pipetap_near` brighter + fin rattle. SCENE_AMB radiator = house. Good "parent asleep in frame 1" framing: cam x 0.55, y 0.5 at zoom 1.3 (keep box 160,700,830,1170).

## slot.py YOUTUBE check (2026-12-19 13:29 run)
`python3 engine/slot.py` now also prints `YOUTUBE TODO:` for every youtube_queue.md row still to upload (file exists, not uploaded/HELD/SHELVED/skipped) and `YOUTUBE MISSING FROM QUEUE:` for any Instagram REEL log line whose video has no queue row, so a run can't forget an upload. "YOUTUBE: queue clear" = nothing to do.

## Rocker scene + rock2 sfx (2026-12-19 14:29 run, Reel 60)
`rocker` = Grandma asleep in a rocking chair beside your bed (profile, facing the bed). Params: rock (0..1 swing amplitude; cosine ±5° about the runner contact, extremes at shot-local 0.05 / 1.05 s), hands (grey fingers curl over the crest rail from behind), face (pale face rises over the rail behind her head), still (breath stops), lamp, glasses. NEW technique: the whole figure is a primitive list (`_rk_parts`) drawn twice: once real, once projected from the night-light position onto the back wall (`_rk_proj`, x1.5) as a soft dark shadow, so the shadow rocks with the chair and shows the thing (tall head) at the reveal for free. Reusable for any lamp-lit figure. Sound `rock2` / `rock2_slow` = CC0 creak slices on the swing extremes + low runner roll (band-limited 4 kHz). SCENE_AMB rocker = bedroom.

## stills.py shows each shot's camera framing (2026-12-19 15:29 run)
- Stills used to render the whole uncropped scene for every shot, so shots that differ only by `cam` (close-ups) all looked identical and framing problems only showed up after the 15-minute render. `engine/stills.py` now crops each still to the shot's base framing at u (cam zoom/centre + keep box, like film2.frame_at without auto-cut beats, punch, drift or shake). `RAW=1` gives the old full-scene view. Always read the stills sheet as "what the viewer sees".
- First catch (Rocking Chair #60): the slipper close-up and the FLASH hands shot were mis-aimed, and the grey hands read as a comb/tentacles under the face. Fixed in noir `rocker`: real hands (back-of-hand cap on the rail, 4 knuckled fingers of different lengths hooked toward us, nails, a thumb, drawn in front of the rail), the face rises higher so a neck separates it from the hands, and the feet hang ~40 px over the rug with a brighter light sliver under them.

## replies.py (2026-12-19 16:29 run)
Save the Windsor Instagram comment pull (comment_id, comment_text, comment_username, comment_timestamp, comment_parent_id, media_id; `_save_result_to_file`) and run `python3 engine/replies.py <file>`: prints `TODO` for every comment by someone else with no reply from us in its thread (oldest first), or `REPLIES: all answered`, plus `VOTES <media> A n / B n` tallied against our first-comment ask ("A or B?" / "A or B, one word"). Catches comments the cache surfaces late (14:31 hushtale + 13:14 brycerad15 arrived after earlier runs had read "nothing new").

## Pocket watch scene + watchtick sfx + grandpa voice (2026-12-19 17:29 run, Reel 61)
`pocketwatch` = Grandpa's den from the couch: dying fire low left (the one light), Grandpa asleep in an oxblood wingback (right), arm over the armrest, pocket watch dangling on its chain (stopped at 12:10), your pillow huge in the foreground. Params: run (watch running, second hand jumps per tick), swing, tick (pillow bob + lint motes + ripple on each tick), lift (the near-left pillow corner folds back at a sliding fold line: couch seat + a long grey hand whose index finger taps its nail on the tick frames), swap (the hand holding the watch eases grey + long-fingered; his real hands fade in on his belly), still, lamp. Ticks from shot-local `_tl` at 0.05 + k*0.5 s, same as sfx `watchtick` / `watchtick_pillow` (low-passed, at your ear) / `nailtick` (CC0 wood tap pitched up). SCENE_AMB pocketwatch = fire. New voice kind `grandpa` (bm_george 0.6 + am_onyx 0.4, 0.84) in voice.py: blends work in VOICES with "a:w+b:w".
Lesson: a "fold back" reveal reads better as a cut-away at a fold line + an upright underside flap than as a lifted polygon (the first try just covered the frame with pillow).

## 2026-12-19 18:29 — Bony hands: `_pw_taper` / `_pw_finger` (noir.py)
- `_pw_finger(x, y, ang, length, curl)` returns the points of a finger that curls along its length (ang 0 = straight down, pi/2 = right); `_pw_taper(d, pts, w0, w1, fill)` draws it tapering from w0 to w1 with round joints. Use these for any monster hand instead of fixed-width lines: three splayed fingers + knuckle ellipses at pts[3] + a dark nail at pts[-1] read as a long grey hand at phone size; fixed-width parallel lines read as a comb or a jellyfish.
- Camera reminder: noir canvas is 900x1600. A cam centre near the bottom edge gets clamped, so a subject low in frame needs a higher zoom (>= 2.3) and cy 1.0 to fill the shot.

## Hairbrush Part 2 states (2026-12-19 19:40 UTC, Reel Hairbrush P2)
- `hairbrush` scene new params: eyes 0..1 (Mom's eyes open, smoothstep-eased, whites + irises + lids + lamp catchlights; brows lift),
  gaze -1..1 (iris shift; -1 = toward the window), smile 0..1 (mouth widens), lift 0..1 (brush raised up-left, clear of her face,
  with two quick dips every 1.1 s = the headboard taps; pair with sfx knock_wall). Reusable for any "the parent is awake and in on it" beat.

## Swapped hands read at phone size (2026-12-19 20:29 run, Pocket Watch #61)
The grey hand that replaces Grandpa's on the watch read as a small squiggle in the camera-framed stills. `_pw_grandpa` now (only while `swap` > 0): draws a dark OUTLINE pass (palm + fingers, +4/5 px, 85 % alpha) under the hand so grey separates from dark clothes, adds a stretched grey WRIST between the cuff and the palm (the arm is too long), and fans the fingers out (spread 0.04 -> 0.26 rad per finger, curl 1.7 -> 0.7) so four long bony fingers with dark nails read separately. Rule for any monster limb over a dark background: outline pass + fan the digits; curled fingers that converge merge into one blob.

## Planeseat scene + plane amb + trace sfx (2026-12-19 21:29 run)
`planeseat` = an overnight flight seen from your seat (Reel 62 Palm Circles). Mom asleep in the window seat with her hands folded in her lap (proof she isn't touching you), her reading light = the one source, your open hand palm-up big in the foreground. Params: trace 0..1 (a grey fingertip from the seat gap draws three circles then presses, on noir.PS_CYCLE 2.6 s, shot clock `_tl`), arm 0..1 (long grey arm rises from the gap with ease + overshoot), grip 0..1 (its fingers curl over your palm; use <= 0.45, 1.0 curls off the hand), still, lamp. Life: wing strobe double-blink 1.4 s, flight-map plane on the seatback screen, dust in the cone, sway + damped turbulence bump every 5.3 s. SCENE_AMB planeseat = `plane` (jet roar 60-450 Hz + vent 600-1500 Hz, low-passed 2.5 kHz). sfx `trace` = three skin rubs (700-2400 Hz, 3-stage low-pass: a single stage leaked hiss to 12 kHz in the test spectrogram) + CC0 cloth + 120 Hz press for the squeeze. Test mix: sound.report ok x2, spectrogram band-limited.
Reusable as a location for any travel story (red-eye, holiday flight home).

## Render claims (inflight.py, 2026-12-19 22:29 run)
Overlapping hourly runs once rendered the same Reel twice (Hairbrush P2, 20:29). Before any render: `git pull --rebase origin main`, then `python3 engine/inflight.py check <slug>` (exit 1 = another run claimed it < 90 min ago: skip and improve something else). If free: `python3 engine/inflight.py claim <slug>`, commit + push workshop/inflight.txt at once, then start run.py. After the render is pushed: `python3 engine/inflight.py done <slug>` in the same commit.

## Hearcheck: hear the narration before rendering (2026-12-19 23:29 UTC)
`python3 engine/hearcheck.py <slug> <PART>` (~35 s after eyes_setup.sh) synthesizes only the narrator/say lines with
voice.speak (hook pace, reveal pace after "...", say= voices), runs whisper.cpp small.en on them and compares word by word
with eyescheck.norm + the homophone rule. Run it right after the DRY SHOW_VOICE read, before run.py. Catches TTS
mispronunciations and wrong words for ~35 s instead of a 15-min re-render. LIMIT (tested): the clean old Palm Circles line
"then a squeeze" passes here, so that miss came from the MIX (sfx/ambience over the word), not the voice -> eyescheck on the
final mp4 stays mandatory; if hearcheck passes but eyescheck fails, lower the sfx/amb under that word instead of rewording.
Also: eyescheck SAME gets "til" -> "till" (whisper's spelling, same sound; first hearcheck on Pocket Watch flagged it).

## Grandpa's real folded hands + slot.py Story lines (2026-12-20 00:29 run)
- noir `pocketwatch` swap: Grandpa's REAL hands on his belly were a beige blob, so the twist didn't read. Now two flannel forearms + clasped hands (outline pass, interlaced finger bands with knuckle bumps, two thumbs on top, fire rim), faded in with the swap. Stills redone in projects/61-pocket-watch-part1/.
- slot.py: the log line regex only matched `| STORY |`, so `| STORY (morning slot) |` lines were missed and slot.py said a Story was DUE when the window was already done. It now accepts any `REEL...`/`STORY...` label.

## slot.py hold windows (2026-12-20 01:29 run)
A backlog line like `videos/46-longest-night-part1.mp4 HELD for Dec 20-21` is now read as a date window (checked against both the
UTC and the Hawaii date): "WINDOW OPEN TODAY -> post at the next Reel slot", "not yet", or "WINDOW PASSED -> re-plan". Seasonal
Reels can no longer sit HELD past their date unnoticed. Write holds as `HELD for Dec A-B` so slot.py can parse them.

## Muffled voice: lines from under the bed / behind a door (2026-12-23 05:29 run, The Last Line #63)
`voice.muffled(a, depth=1.0)`: 2-pole low-pass ~1.6 kHz (wood/mattress eat the highs), +4 dB body bump at 250 Hz, 90 Hz high-pass, a dark 7 ms early reflection (floor gap). No hiss, no band-pass (that is `radio`). In a story: a `say=` shot with `muffle=True` (or `muffle=0.6` to blend). film2 and hearcheck both apply it, so the pre-render whisper check hears the filtered line. Test: Dad's "One more tap, kiddo. Then you sleep down here." transcribed word-perfect dry AND muffled (whisper small.en).

## Bedtimebook scene + nosetap sfx (Reel 63 The Last Line, 2026-12-23)
- noir `bedtimebook`: your bedroom on Christmas Eve from the pillow; tabletop tree on the nightstand = the one light; Dad asleep in a green
  armchair with the poem book face-down on his chest (rides the breath). Params: words (poem lines glow up out of the under-bed dark),
  line (0 "not a creature was stirring" / 1 "and to all a good night"), finger (grey hand grips the quilt edge, foreshortened index finger
  unfolds toward the lens: dip, overshoot, settle), tap (shot-local s of the nose tap: pull back, lunge, defocus, pale ring; use 0.47 with
  sfx `nosetap`), still, lamp, book.
- sfx `nosetap` (one tap at +0.45 s) / `nosetap2` (+0.45 / +0.75): close skin thump 150 Hz + band-limited skin click, no hiss.
- LESSON (render 1): IN-WORLD TEXT must stay out of film2's caption band (CAP_Y 1180 of 1920 = 61%, say text ~57-66%). eyescheck's CLIP /
  overlap warnings caught poem lines under the subtitles and clipped by a 2.1x close-up. Keep diegetic text in the bottom 25% of the frame
  (or above the hook card), and drop it from close-ups.

## Airbed scene + fingerwalk sfx (2026-12-23 07:29 run, Reel 64 Spider Fingers)
- noir `airbed`: Christmas morning from your pillow at the bed edge; amber plug-in nightlight (AB_NL, right of Grandma) = the one light;
  Grandma asleep on an air mattress (granny-square blanket, sleep mask, curlers, BOTH hands folded on her chest = proof); presents by the
  door; your own arm along the bed edge in a snowflake sleeve. Params: walk (0..1 wrist -> elbow -> shoulder/neck), knuck (fingers stretch +
  extra knuckles), lift (fingers raised), still (her breath stops), lamp.
- Steps run on the SHOT CLOCK (noir.AB_STEP = 0.4 s per lift/swing/plant, from P["_tl"]) instead of on the interpolated param, so the new
  sfx `fingerwalk` (7 pats) / `fingerwalk4` (4 pats) at +0.4 s steps lands on every plant whatever the shot length. Reuse this pattern for
  any repeated contact (knocks, taps, footsteps): time the visual on _tl and the sfx on the same constant.
- Lesson (stills): a nightlight placed BEHIND the subject blows out faces/hands at 2x close-ups -> put the source to the side and keep the
  subject glows <= 0.15.

## YouTube reply to-do (ytreplies.py, 2026-12-23)
Save the Windsor YouTube comment pull (comment_id, comment_text, comment_author, comment_published_at, comment_video_id; last_7dT) and run `python3 engine/ytreplies.py <file>`: prints `TODO` for every comment whose id is not in log.md, or `YT REPLIES: all answered`, plus `YT VOTES <video> ...` for 1-3 word comments. Log every YouTube reply as `YT reply <comment_id>` so the next run sees it.

## Tuckbed scene + pat3 sfx (2026-12-23 09:29 run, Reel 65 Snug as a Bug)
- noir `tuckbed`: your bed from the pillow down to your feet; ONE source = a star projector on the nightstand (right) whose cyan
  stars turn slowly (eased wobble) over the walls AND the quilt - a new cool-teal look after six amber-lamp Reels. Mom's arm across
  your chest (FG, ring) + her other hand on your shoulder = "both her hands are on me" proof. Params: tuck (grey hands rise out of
  the dark beside the bed and press the quilt in; quilt pinches + tension creases), pat (3 pats on the SHOT CLOCK, noir.TB_PAT 0.5 s,
  arm reaches over the footboard rail), face (rises over the rail with overshoot; rail redrawn over its chin, fingers hook the rail),
  grip (Mom's fingers curl, knuckles pale), still, lamp.
- `_tb_hand(..., wrist=[pts])`: reusable grey hand with a jointed, tapering forearm through given points. LESSON (stills round 1): a
  straight forearm trailing "back" from a hand seen from above reads as a stick/pole - always route the forearm to where the body
  plausibly is (out of the dark beside the bed, over a rail).
- sfx `pat3` (3 quilt pats at +0.5/+1.0/+1.5 s: 120 Hz body thump + 400-1800 Hz fabric, 3 low-pass stages) / `pat3_slow` (0.8 s apart).
- Voice lesson: whisper hears "three oh four" as "304" and drops the "oh" -> hearcheck FAIL; "three ten" only fails as numerals
  ("3'10"), which is a transcription format, not a mispronunciation. Prefer clock times without "oh".

## board.py: fresh pulls, young Reels, Part 2 trigger (2026-12-23 10:29 run)
- `python3 engine/board.py ig14d.json yt.json [fresh.json ...]`: extra JSON files are newer pulls (the last_3dT pull is often fresher
  than the cached 14-day one) and replace same-media_id rows. Reels under 24 h are tagged `young` and kept out of the medians.
- Last lines: median views of the last 10 Reels (24 h+) with the 2x "Part 2 due" list (skips titles whose next Part already exists),
  and a one-line young-Reel snapshot (views / avg s / hold %) to compare first hours.

## Hullbunk scene + harbor amb + hull_knock sfx (2026-12-23 11:29 UTC, Reel 66 Hull Knock)
- New noir scene `hullbunk`: Grandpa's fishing boat at anchor from the V-berth. One source = moon through a brass porthole that is
  HALF UNDER WATER (sky top, green-black water bottom, sloshing waterline); moonlight caustics ripple on the planks; the WHOLE FRAME
  rolls on a 5 s eased sine (cv2 rotation about the berth, 1.04 scale so no edges show) and `tilt` lists it toward the porthole.
  Grandpa asleep at the wheel through the hatch (red compass practical). Params: rock, knock (two knocks at HB_KNOCK, shot clock),
  hand/knuck (grey fist rises under the waterline and raps the glass, ripple rings), face (pale face under the water), fist (your
  fist lifts), tilt, still, lamp. Masked compositing: things "in the water" are drawn on a copy and only blended inside the glass
  below the waterline (reuse the trick for any window/aquarium/ice view).
- Sound: amb `harbor` (SCENE_AMB hullbunk): hull laps on an irregular 1.1-2.1 s swell, roll-synced hull resonance, CC0 creak
  (-6 st) on each roll turn, a far bell buoy, LP 3 kHz. sfx `hull_knock` (outside, under water: CC0 plank -4 st LP 700 Hz + 90 Hz boom +
  falling-tone glug) and `hull_knock_up` (your own knocks from inside: drier, 2 kHz).
- Lesson: whisper (hearcheck) dropped the first word of a line that starts right after a "..." line ending ("it. Knock back...");
  starting the vote line with a short lead-in ("Do I knock back...") fixed it.
- Lesson 2: "leaned toward" was heard as "lean toward" (the -ed melts into the next t/d). Past tense -ed before a t/d word is a
  risk: reword so a vowel or a pause follows ("leaned in", "leaned... toward it").

## Treehouse scene + treehouse amb + rope_bell2 sfx (2026-12-23 12:29 run, Reel 67 Treehouse Bell)
- noir `treehouse`: inside a backyard treehouse looking at the open doorway. ONE source = the brother's flashlight cone (`aim` 0..1
  swings it from the floor to the sill/rope; tiny output flicker). The doorway view (sky, branches, snowy house roof, warm kitchen
  window, driveway with tyre tracks) is drawn on its own layer and masked to TH_DOOR, so anything "climbing up from outside" is cut
  cleanly at the sill line (TH_SILL) - reuse for any window/ledge reveal. Params: ring (2 rings on the shot clock TH_RING, rope jerk,
  damped bell swing, lagging clapper), basket, taut, climb (+fast), face (+ fingers hooked inside on the sill), aim, grab, pull, still.
- amb `treehouse`: gusts in bare branches (two incommensurate swells), low board body, CC0 creak every ~6 s, rope taps; LP 3 kHz.
- sfx `rope_bell2`: per yank a CC0 creak flick + clapper double-strike on a 1.25 kHz hand-bell modal model (ratios 1/2/2.76/5.4/0.5).
- Lessons (stills): a car-shaped dry patch in the snow reads as a CAR at phone size -> show absence with tracks leaving instead.
  The hook card sits at ~0.24-0.37 of frame height: put the "impossible" object above it and the threat below it (cam cy 0.56).
  Pale grey hands under a flashlight hotspot bloom to white: darker grey + aim the hotspot off them.
- Voice lesson: whisper hears the name "Leo" as "Leah" -> prefer one-syllable hard-consonant names (Max) for kids in stories.

## voice: "close" verb after plural subjects (2026-12-23 13:29 run)
- voice_audit sweep found "her fingers close around mine" (Palm Circles #62) read as the adjective klOs. `_hetero("close")` now
  returns the verb klOz after a plural subject in CLOSE_SUBJ_PL (fingers, hands, jaws, lids, they, ...) or before a motion word
  (around, over, behind, tight, slowly, shut, together). "close to you" / "getting closer" unchanged. Run `python3 engine/voice_audit.py`
  after any story batch; its HETERONYMS list is where wrong readings hide.

## slot.py SLOT planner + undated cap (2026-12-23 14:29 run)
`python3 engine/slot.py log.md` now prints `SLOT <time> UTC:` for every Reel slot in the next 24 h (last Reel + 3 h steps), with the backlog video that will go there: date-locked items (any "Dec NN" right after the filename on the Pending line, e.g. "first slot on/after 00:00 UTC Dec 24", "Dec 25 UTC", "HELD for Dec 20-21") take the first slot on that UTC day, undated ones fill the earliest free slots in order. `EMPTY -> needs a new Reel` = a slot to build for (render ~4 h ahead). The BACKLOG cap now counts only undated videos (seasonal Reels wait for their date and never fill the gap), so the line reads e.g. "3 rendered (1 undated, 2 date-locked; cap 2 undated) -> room to render one".

## Skylight scene + snow_wipe / thud_glass sfx (2026-12-23 15:29 run, Reel 68 Skylight)
`skylight` = an attic bedroom from the foot of the bed, a snowed-over skylight in the sloped ceiling, Dad in the green armchair right,
you under the quilt bottom-left. The moon through the glass is the ONLY light: the room level follows the cleared fraction of the
pane (snow = dim blue, every cleared patch opens a shaft onto the bed), so the wiping itself lights the scene. Params: brush (broom
sweep L->R, ragged edge + visible bristle bar), clear (radius of a wiped circle at SK_C), wipe (long grey hand circling on the glass,
clipped to the pane), glove (Dad's dark glove knuckles, taps on SK_TAP = sfx tap_glass times 0.02/0.34), dent (taps on snow-covered
glass: two finger dents + the snow shivers), face (pale face pressed into the circle), dadlook (head tips up), still, lamp.
Sound: `snow_wipe` (palm wiping packed snow heard through glass: 4th-order 300-2200 band swell + LP 2.4 kHz, CC0 snow crunch -6 st LP,
skin-on-glass squeak every other stroke, period 1.05 s = hand half turn). Lesson: a 2nd-order `_bq` bandpass on white noise leaks a
visible hiss plume to 12 kHz on the spectrogram; use order 4 + a lowpass for noise swells. `thud_glass` = CC0 heavy glass impact
-7 st LP 2 kHz + a frame creak (face against the pane). Hand lesson: thin splayed fingers read as a spider at phone size, fat ones
merge into a mitten; long fingers with a dark outline gap between them read as a hand.

## Chairlift scene + lift_stop / knee_tap2 sfx + chairlift amb (2026-12-23 16:29 run, Reel 69 Last Chair)
- noir `chairlift`: night-ski chair stopped mid-air, seen from in front. One source = the sodium floodlight on the near tower (warm cone + lit snow; a left-to-right light ramp warms the chair). The chair group (hanger, seat, riders, bar, skis, the arm) is drawn upright on its own RGBA layer and ROTATED about the cable grip `CL_PIV` -> a real pendulum: idle wind sway, and with `stop=1` a damped swing from the shot start (5.5 deg, exp(-0.55 t) sin(2.6 t)). Params: bar, dadtap (Dad's mitten to your knee, taps on CL_TAP), stop, arm (grey arm out of the trees to your knee; `tap=1` taps on CL_TAP), grab (fingers across your left ski, knuckles in a row + thumb under), kick, dadlook, still, lamp. Reusable for any lift/gondola story.
- Pattern worth reusing: rotate a whole drawn group with cv2.warpAffine on its RGBA layer for swinging things (hanging chairs, lanterns, swings, hammocks) instead of rotating each point.
- sound: `lift_stop` (CC0 heavy impact -12 st LP 1.4 kHz + low thump + CC0 latch, creaks on the pendulum turning points 0.55/1.76/2.97 s), `knee_tap2` (2 CC0 soft impacts + cloth at CL_TAP), amb `chairlift` (wind body + whistle band <1.6 kHz, CC0 hanger creaks every ~3.4 s, rare far cable ticks; no motor hum since the lift is stopped). Test mix: report ok, spectrogram clean.
- hearcheck catch: "Lift your feet" -> whisper heard "left" (lift/left are one vowel apart in Kokoro) -> reworded "Pull your feet up." Avoid "lift" as a lone imperative at the start of a line.

- run.py line-buffered output (2026-12-23 17:29): stdout/stderr are line-buffered at import, so `nohup python3 engine/run.py OUT > OUT/render.log &` shows progress lines while rendering instead of an empty log until the end.

## Pull-out scene + handwriting (2026-12-23 18:29 run, Reel 70 "Scoot Over")
`pullout` = Grandma's basement pull-out couch, camera low behind you over the couch-back cushions; Maya against the far arm lit only by her phone. Params: word ("|" = new line, glyphs S C O T N I G H V E R in _PO_GLYPH; add more as strokes in a 0..1 box), write (0..1, strokes drawn one at a time, each eased, letters stay as grooves), fing (grey finger out of the cushion crack, tip rides the pen), mwrite (Maya's own arm writes NIGHT), look, still, type, lamp. `_po_strokes` / `_po_partial` are reusable for any "something writes" beat (fogged glass, frost, dust). Sound `backwrite` (7 strokes) / `backwrite3` (3) = fabric drag 300-1500 Hz + 140 Hz press per landing. Lesson: draw-order matters for anything written ON a character (grooves must come after the body), and a hook card at cy 0.6 covered the proof (phone) -> cy 0.47.

## Christmas bed scene (2026-12-23 19:29 run, Reel 71)
`xmasbed` = Grandma's guest bed on Christmas Eve, camera at the pillows. The only light is a string of old big bulbs on the headboard rail (per-bulb twinkle; `drop` kills the bulb nearest the thing). Params: reach (grey arm over the rail, elbow hooked on it), tap (two fingertips double-tap your closed lids on a 1.2 s cycle - sfx `eyelid_tap` uses the same rhythm), face (a grey face rising behind the rail; the rail + spindles are redrawn in front of it), mtap (Mom's own ritual taps), whisper (Mom's lips), squeeze (your eyes screw tighter), still, lamp. Lessons from 4 still rounds: a fringe made of separate strokes reads as hash marks (use one chord); an arm coming straight down from the face reads as a neck (start it off to one side with an elbow); a square palm with thin straight fingers reads as a robot grabber (rounded palm + thumb + curled knuckles + nails); rim-light arcs on a forehead read as a headband (put the rim on the hair outline). hookframe flags bright decor (the bulbs) under the card as CARD COVER even when the impossible detail is clear below it: check by eye.

## fccheck.py: first-comment drafts checked at prep time (2026-12-23 20:29 run)
`python3 engine/fccheck.py "draft" [...]` or `python3 engine/fccheck.py --log log.md` scores first-comment / reply drafts with ig-human
detect.py (PASS = 75+; exit 1 if any needs a rewrite). The four pending drafts all scored 69-71 (REVIEW, weakest BURSTINESS) because they
share one shape: one long sentence + an ALL-CAPS vote line ("caps-shout" tell). What passes (80-86): a short sentence, then a long one with a
casual turn ("Problem is," / "Funny thing is,") and one concrete detail (a time like 9:40 or 12:01), vote words in normal case inside a
question, then "Drop one word. Part 2 goes with whatever wins." Vary the casual turn per post (never repeat a line). Run it when writing the
first-comment draft at prep time, not at posting.

## Render progress lines (2026-12-23 21:29 run)
- film2.render prints `<slug> frame i/N (pct%) Ns elapsed, ETA Ns` every 5 s of video (flushed), so `nohup run.py OUT > OUT/render.log`
  can be polled while it runs (the 17:29 line-buffering fix alone left render.log empty until the end: nothing was printed per frame).
  Use `tail -1 OUT/render.log` instead of watching the .v.tmp.mp4 grow. Xmasbed (#71) renders slowly (~25+ min for 40 s): many
  per-bulb glows per frame; reuse its stills for checks rather than re-rendering.

## Cousin-row scene + count_tap sfx + _cr_limb (2026-12-23 22:29 run, Reel 72 Head Count)
- noir `cousinrow`: a row of five sleeping bags on Grandpa's living-room floor (4 cousins + one extra), the tree's mini-lights = the one
  light (upper right), Grandpa asleep in a recliner at the back left with both hands on his belly. Params: count (0..5, one forehead tap per
  whole number, landing at .5; CR_HEADS lists the five heads far -> you), reach, tapt (held-shot tapping), gtap (Grandpa's ritual hand),
  face (the extra bag's hood opens on a grey face), whisper, squeeze, still, lamp, drop.
- `_cr_limb(img, p0, ctrl, p2, w0, w1, col, dk)`: reusable soft tapering limb along a quadratic curve (outline pass + fill). LESSON
  (stills round 1): a polyline arm of one width reads as a pole / desk lamp; a curved, tapering limb with a big hand reads as an arm.
- sfx `count_tap1..4` time each tap by inverting film2.V's smoothstep (tap i of N where smoothstep(k) = (i + 0.5) / N), so a sound
  lands on the frame where a param-driven picture event happens. Use the same trick for any [a, b] param that triggers an action.
  `count_tapt` = one tap per 1.1 s for held shots (noir tapt).

## 6.8x faster renders: bounding-box compositing in shapes()/add_layer() (2026-12-23 22:29 run)
- Every shapes()/add_layer() call used to Gaussian-blur and composite a full 900x1600 float layer, even for a 20 px eyelid. Now it
  takes the drawn bounding box (alpha getbbox), grows it by the blur's reach (4 sigma + 2 px) and blurs/composites only that crop.
  `_blur_box` reflects the sides that touch the canvas edge (cv2's old default BORDER_REFLECT_101) and zero-pads interior sides, so
  the output is PIXEL-IDENTICAL: all 68 scenes diffed against the old noir.py at max diff 0.0000.
- Measured: cousinrow 2.08 s -> 0.19 s per scene draw; Head Count full render 150 frames in 34 s vs 230 s (1089 frames ~4 min instead
  of ~28). Renders that took 15-30 min now take ~3-5 min, so a run can render, check, fix and re-render inside the hour.

## Sled-path scene + boot_tapt sfx + snowpath amb (2026-12-23 23:29 run, Reel 73 Still On?)
`sledpath` = POV from a wooden toboggan being pulled home through pines at night. The ONE light is an oil lantern hanging from the
sled's curl. Params: mtap (Dad's sleeve + red mitten taps your right boot: the ritual; hides the far Dad), reach/tap (grey arm from
the bottom-left edge = from behind you, two fingertip taps per 1.2 s on noir.SL_TAP, shot-local), grab (grey hand over the left rail),
face (half a gaunt grey face at the left edge), whisper (Dad's head turns), stop, still, lamp. Dad walks on noir.SL_STEP = 0.55 s of
GLOBAL time and amb `snowpath` puts a CC0 snow-footstep crunch on every 0.55 s, so his steps land on the picture's foot plants.
`boot_tapt` = the tap pairs on the same shot-local clock as the picture (film2 fires sfx at shot start + 0.02, so the sfx subtracts it).
Reusable for any woods / walk-home / sled story; the POV-down-your-own-legs framing works for any "something touches your feet" beat.

## Pew scene + shoulder_sq sfx + church amb (2026-12-24 00:29 run, Reel 74 Back Row)
- New noir scene `pew`: a candlelight service seen from the pew in front, looking back at Mom (left) and me (right) in the back row.
  Our two candles (paper drip guards) are the one light; `_pw_flame` = reusable small candle flame (flicker + sway; s < 0.05 = out,
  a smoke thread instead). Params mtap (Mom's arm round me, squeezing my near shoulder on noir.SL_TAP), reach / sq (a grey arm up
  from behind the pew back in the gap between us onto the SAME shoulder, knuckled fingers squeezing on SL_TAP), face (gaunt face rises
  behind the rail, rail redrawn in front), drop (row-end candles go out), whisper, look, still, lamp. `_pw_hands` redraws hands +
  candles over the sleeves so the candles stay the brightest thing.
- New sfx `shoulder_sq` (CC0 cloth grab + pitched-down soft impact on the SL_TAP clock), new amb `church` (still hall air, far CC0 pew
  creaks, coat rustles; no singing/organ = no music). SCENE_AMB pew -> church.
- Hearcheck lesson: "We're the back row" was heard as "with a back row" (contraction + "the" smear) -> reword to plain words.

## hookvariety HOLD CHECK covers every unposted render (2026-12-24 01:29 run)
HOLD CHECK used `full[-10:]` (stories.py file order), so a Reel written early but posted late (#63 Last Line) was never checked and nearly shipped with the weak only-knows hook. It now checks every story whose videos/<slug>-partN.mp4 exists and is not in youtube_queue.md (plus the prepped tail), skipping log.md "#NN ... SHELVED". Run `python3 engine/hookvariety.py` in every in-between run: a WEAK HOLD on a rendered Reel = score a dont-asleep-but alternate (75+), swap the `hook=` and re-render (~5 min) before its slot.

## Backdoor scene + bells3 sfx (2026-12-24 04:29 run, Reel 75 Grandma's Bells)
- New noir scene `backdoor`: the mudroom back door from the kitchen doorway (kid height), 3x2-pane window at y 550-910 so the hook
  detail sits BELOW the card at hook cam cy 0.39. Everything outside (yard, snow, Grandma memory, grey fist + bells, too-tall face) is
  drawn on a copy and pasted only inside GB_WIN, then the muntins/frost go over it: a clean way to show things THROUGH glass. One
  light = the electric window candle by the door, lighting HER strap of bells on the hook (it never moves = proof). Params: gma, ring,
  shake, fig, smile, breath, hook, lamp, snow. Static room + yard cached: 30 s Reel rendered in ~2.2 min.
- New sfx `bells3`: a strap of sleigh bells shaken in a 3-shake rhythm on the picture's clock (noir.GB_RING 0.25/0.55/1.15 s per
  2.0 s, shot-local), three bell sizes (modal synthesis), low-passed 5 kHz (heard through the glass) + CC0 leather creak. Spectrogram:
  bell partials show as short lines at 2-5 kHz, no hiss block. SCENE_AMB backdoor = winterwin.

## Barn scene + barn amb (2026-12-24 05:29 run, Reel 76 Last Stall)
- New noir scene `barn`: Grandpa's barn aisle at midnight from a hay bale at kid height. One light = the kerosene lantern on the left
  post (brighter in memory shots via gpa). Left: Grandpa on the hay bale (gpa 0 = asleep, chin down, hands folded, slow breath; gpa 1 =
  awake, hand cupped at his mouth doing the animal voice). Right: Bessie the cow lying in the straw, brass bell on her neck (hook = glint
  on the bell = proof she's right here). Far end: the LAST STALL (BN_STALL), black top half over a cross-braced half-door. hand = long
  bony grey fingers curl over the door rail (bigger + knuckle creases + pale nails after stills round 1: the first version was unreadable
  at phone size); fig/smile/chew/breath = a long grey face with a rounded skull rises over the door, chewing a straw. The door is redrawn
  over the face's neck, then the fingers again on top. Static barn cached: 32.6 s Reel renders in ~2.5 min.
- Lesson (hook framing): hookframe.py passed at cy 0.52 but in the render the card's second line sat ON the fingers. Check the frame-0
  still from the render sheet, not only hookframe's numbers; cy 0.43 fixed it (card 0.01 overlap).
- New amb `barn` in sound.py: low wind on the boards with a narrow ~700 Hz gap whistle only on gust peaks, Bessie's breaths on the
  picture's 4.2 s bob clock, rare quiet straw rustles (1.5-4 kHz), low board creaks (<700 Hz). SCENE_AMB barn -> barn.

## pace.py: first-hours pace vs earlier Reels at the same age (2026-12-24 06:29 run)
board.py only compares Reels after 24 h, so a read like "Scoot Over 22 v at 1 h" had nothing to compare with. `python3 engine/pace.py ig.json` (the same 14-day Instagram pull board.py uses) appends a snapshot of every Reel under 48 h to workshop/pace.csv and prints each one against the median of earlier Reels' first snapshot in the same age bucket (1 h buckets to 6 h, then 6 h): FAST (x1.5+), SLOW (x0.6 or less), normal, or "building" until 3+ Reels have a snapshot there. Run it every run right after board.py; after ~1-2 days of hourly runs every bucket is filled. Use: a SLOW Reel at 3-6 h with a normal hold = distribution, not the video; SLOW + low hold = check its hook/frame 1 before the next Reel with the same formula goes out.

- 2026-12-24 07:29: `python3 engine/pace.py --backfill` (one-off, already run; re-running skips rows it has) adds the early-hours reads written in log.md as pace.csv rows marked `pulled_utc=log:<run>`. pace.py now prints titles (from youtube_queue.md).

### ytmeta.py (2026-12-24)
`python3 engine/ytmeta.py <NN-name-partK> "<title #shorts>" "<first comment>" [extra,tags]` prints the youtube_upload_video fields (description = first comment, caption body minus ask/hashtag lines, AI-voice note, 3 hashtags incl. #shorts; tags; cat 24; public) and exits 1 if the title is 70+ chars, lacks #shorts, or the first comment is missing. Use it for every upload.

- 2026-12-24 10:29: STALE cache guard. Windsor's Instagram cache (no on-request refresh on our plan) can sit unchanged for 2+ h: Santa Can't Come read 138 v at 1.0 h and again 138 v at 2.0 h, which pace.py filed as a 2-3 h row and called x2.17 FAST. Now a snapshot with the same views as that Reel's previous snapshot 0.75 h+ earlier prints STALE and is not filed, and such rows already in pace.csv are dropped from bucket medians (drop_stale). Read a STALE line as "no new data", never as "stalled".

## postlog.py (2026-12-24 11:29 run)
`python3 engine/postlog.py <NN-name-partK> "<Title Part K>" <ig_media_id> <first_comment_id> <raw_sha> [<yt_id>] [--when HH:MM] [--dry]` writes the Instagram REEL log line, the YouTube UPLOAD line and the next numbered youtube_queue.md row in the exact formats slot.py / queuesync.py / pace.py parse. Refuses (exit 1) if the media id, the video path (as an IG REEL) or the YouTube id is already logged, or the file is missing, so overlapping runs can't double-log. Use it right after posting, together with ytmeta.py; no more hand-typed log rows.

## board.py reach-lag guard (2026-12-24 12:29 run)
Instagram Insights fills media_reach hours after media_views (Head Count at 1 h: 123 views, reach 7), so views/reach printed "replay 17.57" at the top of the board. A views/reach ratio over 3 is now shown as `lag` and left out of the replay median; real replay ratios sit around 1.0-1.5.

## board.py cache-age header (2026-12-24 13:29 run)
board.py's first line now reads the pull's `cache_age.instagram` and prints `IG cache age N min: numbers as of ~HH:MM UTC`, plus `(CACHED: ...)` at 45 min+. Windsor's IG cache on our plan is often ~1 h old and cannot be force-refreshed, so log the young-Reel numbers with that "as of" time, never as the run time.

## postpack.py (2026-12-24 14:29 run)
`python3 engine/postpack.py <NN-name-partK>` prints everything a posting run needs: raw + jsDelivr URLs at the latest commit holding videos/<slug>.mp4, the caption file, and the LATEST first-comment draft + YouTube title from log.md lines that name the video (Pending lines are cut at the next "N)" item so a neighbour's draft is never picked up). Exits 1 when the title or first comment is missing, the title is 70+ chars / lacks #shorts, or the Reel already has an Instagram REEL line. Run it at prep time (after writing the drafts) and at posting time; feed its title + comment to ytmeta.py, then the ids to postlog.py. When adding drafts for an already-rendered Reel, log them on a line that contains the videos/ path.

## replies.py comment-cache blind spot (2026-12-24 15:29 run)
Windsor's Instagram COMMENT cache is often far older than the media cache (8 h this run vs 3 h). replies.py now prints its first line as `IG comment cache N h old: comments as of ~HH:MM UTC` and, at 45 min+, lists the Reels (from log.md IG REEL lines) posted after that time: "all answered" does NOT cover them yet. board.py and replies.py exit quietly when piped into head (SIGPIPE).

## board.py length buckets (2026-12-24 16:29 run)
board.py prints `by length (24 h+, after rules)`: median views, average seconds and hold % for Reels <=33 s, 34-40 s and >40 s (posted after the research rules). Hold % alone flatters short Reels, so read views + avg seconds too. First read: <=33 s n=7 median 423 views / 12.1 s / 38%; 34-40 s n=25 193 / 11.7 s / 33%; >40 s n=17 159 / 14.0 s / 30%. Short Reels keep the same seconds and win on views: aim new Part 1s at 28-33 s (about 75-90 words).

## board.py top 3 vs bottom 3 (2026-12-24 17:29 run)
board.py now ends with `top 3 (7 d)` / `bottom 3 (7 d)`: story Reels of the last 7 days (24 h+) by views, each with length, hold % and the hook formula of its YouTube title (hookvariety.formula; needs the yt.json pull with video_title), then `top3 vs bottom3` medians for length, hold and Part 1 share. Paste it into log.md as the step-5 comparison. First read: top = only-knows / dont-asleep-but hooks at 44% hold; bottom = object-led "other" hooks and a Part 2 at 21%.

## Stairtop scene + paper_rip sfx (2026-12-24 18:29 run, Reel 77 Five O'Clock)
`stairtop` = Christmas morning from the top step looking down the stairs into the living room. Params: kid (0..1 memory: brother awake, grin), sit (0..1 tall grey figure seated by the tree, back to us, paper crown), rip (paper bits + elbows working on noir.ST_RIP = 1.3 s), turn (0..1 head turns round to face us), smile, tag (glint on my box's name tag, bottom step), hook (rim light on the sleeping brother), lamp. Keep box for the hook framing at zoom 1.3: ST_KEEP (178, 380, 848, 1330). Sound `paper_rip` = band-passed noise sweep rising 0.9-2.6 kHz -> 2.6-4.4 kHz per tear + fibre crackle + crinkle, low-passed 4.5 kHz, gain 0.09, on the same 1.3 s clock.

## Stairtop figure reads as a BACK (2026-12-24 19:29 run, Reel 77 Five O'Clock)
QA nit fixed: before its head-turn the seated figure's back read as a faceless FRONT (round grey spine "buttons" + oval shoulder blades looked like a coat and chest). Now: vertebrae are wide flat dim diamonds, shoulder blades are angular wings pointing in with a crease line, and the back of the head gets ears + 11 lank swaying hair strands under the crown + the crown's glued seam. When turn>0.5 the face draws exactly as before, so the head-turn reveal now reads as a real 180.

## postpack.py prints the full package (2026-12-24 20:29 run)
When title + first comment are found, postpack.py also runs ytmeta.py and prints its JSON (pass those fields straight to youtube_upload_video) and an `AFTER POSTING: python3 engine/postlog.py ...` line with the slug, a Title Part K guess and the commit sha filled in; only the ids and --when are left. One tool -> Instagram post, first comment, YouTube upload, log rows.

## replies.py honest comment-cache freshness (2026-12-24 21:29 run)
Windsor's `cache_age.instagram` dates the OLDEST cached day, not the newest row: this run's "14 h old, as of 07:31" comment pull held a visitor comment from 16:31 and our 20:31 first comment on Grandma's Bells, and the old header listed five Reels as "not visible yet" while one of them had an unanswered comment. replies.py now also prints the newest visitor comment time when it is later than the cache_age time, and leaves a Reel out of the "not visible yet" list when any comment on its media id (our first comment included) is in the pull.

## replies.py reads logged replies (2026-12-24 22:29 run)
Windsor's comment cache lags OUR replies too: the 21:31 reply to @official.korry was not in the 22:29 pull, so replies.py listed that comment as TODO again (a double-reply risk). replies.py now reads log.md `| REPLY |` lines ("comment <id> -> reply <id>") and counts those comment ids as answered. Keep logging every reply in that exact format.

## replies.py counts sentence-case votes (2026-12-25 00:29 run)
Since ~Dec 23 our first comments ask in sentence case ("Jump off or stay on? Drop one word."), which the ALL-CAPS ask regex missed, so those Reels printed no VOTES line (Still On? P1's STAY ON vote had to be hand-counted). replies.py now also reads the question right before "Drop one word" / "One word" (up to 3 words per side) and upper-cases both options for the tally. First read: Still On? P1 JUMP OFF 0 / STAY ON 1.

## board.py: rendered next Parts are not "due" (2026-12-25 01:29 run)
`Part 2 due` only skipped a title whose next Part was already POSTED (youtube_queue.md), so Still On? Part 1 stayed "due" for hours while videos/73-still-on-part2.mp4 sat rendered in the backlog (a double-build risk for a run that skims the line). board.py now checks videos/NN-name-part(K+1).mp4 on disk and prints those separately: `next Part already rendered (post it): Still On? Part 1 -> videos/73-still-on-part2.mp4`.

## board.py / postpack.py series titles (2026-12-25 02:29 run)
postpack's postlog guess turned "still-on" into "Still On Part 2", while Part 1 is queued as "Still On? Part 1", so board.py would have kept listing Still On? Part 1 as due/"post it" after Part 2 went out (title match was exact). board.py now matches Parts ignoring case and punctuation, and also counts a Part as followed when videos/...-part(K+1).mp4 is a posted queue row. postpack.py now takes the series title from Part K-1's youtube_queue.md row ("Still On? Part 2").

## Airbed Part 2 params + "dark things need shapes()" (2026-12-25 03:29 run, Reel 64 Spider Fingers Part 2)
`airbed` gets Part 2 params: mask (0..1 Grandma's sleep mask slides up onto her curlers, open eyes fade in, pupils turned to you), shake (eased 1.1 s head swing), mouth (silent mouthing on a 0.32 s syllable clock; awake + mouth 0 = lips pressed small), gap (two eyes in the black gap under YOUR bed, blink every 3.7 s, grin above 0.6), grip (four grey fingers hooked over your bed edge), pull (quilt slides toward the gap with small sin^6 tugs, never a constant glide). walk can run backwards ([1.0, 0.0]) for a retreat.
Lesson: `add_layer` is ADDITIVE light, so anything dark drawn with it (pupils, mouths, creases) disappears and eyes read as glowing blanks. Draw dark detail with `shapes()` (alpha-over); keep `add_layer` for glints, rims and glows.

## eyescheck.py: model-less cache guard (2026-12-25 03:29 run)
In a fresh container `eyes` + `whisper-cli` can be on PATH while the small.en MODEL is missing: `eyes index` then writes an empty transcript ("no whisper.cpp model found"), eyescheck printed "words 0% heard as written", and that empty index stayed cached under the file's hash, so re-running after setup still said 0%. eyescheck now also checks the model file before skipping eyes_setup.sh, and renames any cached index whose transcript says "no whisper.cpp model" (".nomodel-<time>", never deleted) so it re-indexes. Spider Fingers P2 went from a false 0% to 100% heard.

## pace.py: OLDER-cache guard (2026-12-25 04:29 run)
Windsor sometimes serves an OLDER cached copy of the 14-day Instagram pull than the previous run got (this run: Still On? P1 787 v after 1,250 v an hour earlier; followers 10 after 12). pace.py filed those as new snapshots. Now a snapshot with FEWER views than any earlier pull of the same Reel prints `OLDER cache (an earlier pull already had N v) - not filed`, a WARNING line closes the output, and drop_stale() leaves such rows out of bucket medians. Fix for the numbers: also pull `last_3dT` (it came back with an empty cache_age = live) and pass it to board.py as a fresher file: `board.py ig14d.json yt.json ig3d.json` (use `[]` in a file as yt.json when YouTube quota is out). pace.py also exits quietly into head (SIGPIPE).

## film2 CARD-SAFE hook beats + cousinrow Part 2 params (2026-12-25 05:29 run)
- film2 auto-cut: the odd "detail" beats of the HOOK shot used the normal x1.42 push, which slid the impossible thing up under the hook card (Head Count P2 render 1: "EMMA'S GREY." printed across her face at 1.7 s, while hookframe.py - which only checks the wide frame - said OK). Hook detail beats now use a gentle x1.12 push + 4% sideways shift, so every beat of the hook stays near the hookframe-checked framing. Other shots unchanged. Check the f52 / f104 tiles of the check_animation sheet on every new hook.
- `cousinrow` Part 2 params: eyes (your eyes open, looking up the row), empty (the fifth bag hangs open and flat, zip line down its side), emma (cousin 3 drains grey, longer face, dark sockets, pin pupils on you), esmile, mouth (0.34 s syllable clock). Still lessons: centre hair strands read as cage bars; a fringe chord over a round face clipped it into a grey box (use a long oval face + side strands only).

## sledpath Part 3 view + noir._sprite + voice "mimic" (2026-12-25 06:29 run, Still On? Part 3 prepped)
`noir._sprite(img, fn, s, src, dst)` draws any full-size drawing function at scale s (src point lands on dst). It draws twice, on a black and a white canvas, and recovers the exact coverage mask as 1 - (white - black), so existing scene parts (Dad, the sled) can be reused small in the distance without redrawing them. sledpath Part 3 params: off (you jumped: low POV lying in the snow, boots up from the bottom, no sled under you), far (0..1 Dad + sled shrink down the path; the lantern leaves with them, foreground darkens), rider (the grey thing sits up in your seat wearing your blue mittens), rturn (its head turned all the way round at you: two sockets, pinpricks, too-wide smile). Dad and the sled are two sprites (sled x1.06 closer, a taut rope between) because one sprite sat the rider on Dad's boots. Voice kind "mimic" = the narrator's own voice, slower, thin (highpass 180) and doubled by a 14/31 ms comb: the thing speaking in YOUR voice, almost right, hollow; no pitch shift.

## replies.py safety + letter votes (2026-12-25 07:29 UTC)
- Comments joking about guns, drugs or real violent criminals ("pull out a drac", "penjamin") print as SAFETY: count the vote, and reply only if the reply can ignore the slang entirely (our audience skews young).
- Bare "A"/"B"/"1"/"2" answers count as the first/second option in the vote tally.
- When a Part 2 was rendered before any vote and the first vote picks the other branch, rewrite the branch line and re-render before posting (Spider Fingers P2: PEEK -> PLAY DEAD, ~6 min render).

## sledpath WAVE BACK params + vote-branch swap (2026-12-25 09:29 run, Still On? Part 3)
The first Part 2 vote arrived as WAVE BACK after Part 3 had been rendered on the JUMP OFF branch, so Part 3 was rewritten and re-rendered before its slot. New sledpath params: `mwave` (your right blue mitten leaves the rail and waves), `fsmile` (the grey face's thin mouth curls into a too-wide smile), `hug` (two grey arms come from behind you round your waist, fingers laced; drawn at y~1420 because the canvas is 900x1600 and anything at y>1600 is off-frame). The superseded branch stays in stories.py as `SLED3_JUMP` (not in STORIES) so either branch can be swapped back in one line. Rule kept: when a vote lands before the slot, follow it and re-render; the LINT step catches captions whose vote options no longer match the spoken last line.

## Hook card position: card_y (2026-12-25 12:29 run)
The hook card is drawn at a fixed band (lines at y 520 and 685). When the impossible thing sits in that band and the camera cannot pan it out (the scene edge clamps cam cy), set `card_y=<y>` on the hook shot (e.g. 1250 puts the card below the subject). film2.draw_hook, hookframe.measure and stills.py all read it; hookframe's "below" number becomes the share of detail off the card band. First use: Still On? P4 (card 0.54 WARN -> 0.06). sledpath gained `dturn` (Dad turns round, eyes up) and `rise` (the grey face rises above your head).

## board.py uses pace.csv when the pull is an OLDER cache (2026-12-25 13:29 run)
Windsor sometimes serves an older Instagram cache copy (13:29: 8 Reels read lower than the 12:29 pull). board.py now reads pace.csv and, for any Reel whose pull views are below its best pace.csv snapshot, shows that snapshot's views + avg watch instead (row marked `(pace.csv: pull was older)`, plus a NOTE count), so the leaderboard, top/bottom 3 and the 2x Part 2 rule never step backwards on a stale copy.

## pace.py TOO FRESH + force_refresh tip (2026-12-25 15:29 run)
A Reel read under 3 h old with fewer than 25 views is not filed (TOO FRESH): Windsor fetched it minutes after posting, so the age is wrong and it skewed the 1-2 h bucket. When a pull looks old (cache_age > 2 h, 3+ STALE or any OLDER rows) pace.py prints a TIP: re-pull `last_3dT` with get_data `force_refresh=true` (15:29: the plain pull was 3 h old, the forced one came back with empty cache_age and newer views on every Reel) and feed THAT file to pace.py and board.py.

## whiteout scene (2026-12-25 16:29 run, Reel 78 Whiteout)
Side view of a blizzard field, Mom walking uphill to the right with a swinging lantern (the one light) and a baby bundle (both hands busy), me roped to her belt. Params: walk, tugf (rope 1 double tug), mytug (my tugs back), rope2 (0..1 second rope from my back belt; 0.6 = lying slack in the snow as a rewatch detail), tautb (slack -> taut), tugb (back-rope tugs jerk me left), shape (tall grey figure in the left haze holding rope 2), lean, whisper, lamp. Tugs use WO_TUG = 2.2 s with pulses at 0.25/0.60 s shot-local; sfx `rope_tug2` uses the same clock. The haze is applied AFTER the shape is drawn, so the shape must stay darker than the haze (66,70,84) to read at phone size. amb `whiteout` = gusty wind below 1.8 kHz + CC0 snow footsteps.

## postpack.py: Part-aware "#NN" lines + colon-less drafts (2026-12-25 17:29 run)
Every Part of a series shares one Reel number (#73 = all Still On? Parts), so postpack's "(#73" match picked up Part 1's RE-RENDERED line and offered Part 1's YouTube title ("...tapped your boot twice") for Part 4. A "#NN" line now only counts for this Part when it names the same Part ("P4" / "Part 4" / "PART 4"; a line naming no Part counts only for Part 1). Lines naming the exact videos/ path are unchanged. The first-comment regex also accepts `first comment "..."` without a colon. Always eyeball TITLE against the hook before posting.

## pace.py PLATEAU vs STALE (2026-12-25 18:29 run)
A force_refresh 14 d pull printed 9 STALE rows + the "re-pull" TIP, yet every Reel under 12 h had grown (Still On? P3 397 -> 409). The flat rows were 20 h+ Reels that had stopped growing. Now, when any Reel under 12 h grew since its last snapshot, a flat Reel aged 20 h+ prints PLATEAU (real, not filed) and does not count toward the TIP. STALE + TIP still fire when the young Reels are flat too (a truly old cache copy).

## sledpath Part 5 params push / grip / peek (2026-12-25 19:29 run, Still On? Part 5 prepped)
noir._sl_p5: push (your two blue mittens leave the rails and shove left; rail mittens hidden while pushing), grip (two big grey hands
reach up from BEHIND the sled, outside the rails, and curl long fingers over both rails at knee level; knuckles flex on a 0.9 s cycle;
snow SPRAY kicks up at both bottom corners = something being dragged), peek (the top of a grey face rises over the bottom-right
corner, pinprick eyes on you). Lesson from the stills: anything at the very bottom edge gets cropped by hook zoom 1.3 - put the
proof at knee level (y ~1330 in the 900x1600 canvas) or higher, and keep boxes to one side when both corners won't fit.

## postpack.py branch check (2026-12-25 21:29 run)
Still On? P5 was rendered on the PUSH HER OFF branch, then the P4 vote came in LET HER RIDE and the story + caption were re-written and re-rendered. postpack.py now refuses (NOT READY) when (a) the caption's line 1 lacks one of the story dict's `choice` options (BRANCH MISMATCH) or (b) the caption file was committed 2+ minutes after the video (CAPTION NEWER THAN VIDEO), so a caption for one branch can never go out on a render of the other. Commit caption and video together after a re-render.

`carwash` (2026-12-25 23:29, Reel 80 Car Wash) = POV from the back seat facing my side window in a tunnel car wash at night. One warm source: the lobby viewing window on the far tunnel wall with Dad silhouetted (coffee + phone at ear = the "he's outside" proof), cold blue LED strip for the tunnel. Params: hand (grey palm + long forearm flat on the OUTSIDE of my glass, foam wiped away around it), spread, drag, press (pulse on noir.CWH_T 2.4 s at shot-local 0.30 s: palm whitens/flattens), myhand (my hand rises to the glass), dadpalm (Dad's palm on the lobby glass), drop (cup falls inside the lobby), mouth, brush (blue drum position, None = slow auto sweep; -0.4 = off frame right), foam, lobby. Life: spinning brush strands + suds, spray streaks, foam clusters sliding down, droplet trails. SCENE_AMB carwash = `carwash` (through-glass rumble, spray, brush whir AM 6 Hz, CC0 water taps, CC0 conveyor creak, LP 2.8 kHz). sfx `glasspress` = CC0 soft heavy impact -3 st + CC0 light glass -7 st LP 2.5 kHz + CC0 creak +4 st squeak, on the press clock. Render: sound.report clipping 0, hush -28.6 dB, spectrogram band-limited.

## ytreplies.py: action history + handle-logged replies (2026-12-26 00:29 run)
Pull YouTube comments with last_30dT. Feed Windsor `get_action_history connector=youtube` (save to file) as the 2nd arg: `python3 engine/ytreplies.py ytc.json hist.json`. Successful reply_to_comment ids count as answered, as do handles named on a YouTube reply line of a run dated on/after the comment (pre-Dec-23 logs used handles, not ids). Vote filler (bro, brooo, lol, now) is dropped from tallies.

## board.py back-fills Reels outside the pull window (2026-12-26 01:29 run)
The fresh force_refresh pull is last_3dT, so every Reel older than 3 days dropped out and "top 3 (7 d)" quietly became a 3-day list. board.py now adds any youtube_queue Reel (14 d or younger) that the pull missed, using its best pace.csv snapshot (posted time = pulled_utc - age_h), marked `(pace.csv only: outside the pull window)` plus a NOTE count. Reels posted before pace.csv began (2026-12-24 06:31) are still missing: for a full week view, pass a 14dT pull as arg 1 and the fresh 3dT pull as a 3rd arg.

## sledpath porch / gma / gwave + voice contraction fallback (2026-12-26 02:29 run, Still On? Part 6 prepped)
noir._sl_porch: porch (0..1, eased) grows the far home glow at the vanishing point into a log cabin (snowy roof, two warm windows,
door, porch bulb, drift) behind Dad; gma (0..1) = the real Grandma on the porch steps right of Dad (white hair, nightgown, shawl,
hand lantern that sways), gwave lifts the lantern arm. Drawn before Dad, so Dad + Lily stay the nearest silhouette. Hook card over
this framing needs card_y ~900 (the path between Dad's boots and the sled lantern).
voice.py: an unknown contraction (why'd, how'll, where've, ...) is now base word + clitic sound (d / l / v / ɹ / z) with the base's
primary stress, instead of being spelled out letter by letter; it is listed under GUESSED in the DRY check.

## pace.py: REFRESH REFUSED (2026-12-26 03:29 run)
force_refresh=true is not always honoured: at 03:29 Windsor served a 2 h cache with the note "Your plan does not include data refresh on request". pace.py now spots that note and prints `REFRESH REFUSED ... Don't re-pull this run` instead of the re-pull TIP, so runs keep the last fresh numbers (board.py already back-fills from pace.csv) rather than burning a second pull.

## pace.py: REFRESH REFUSED BUT FRESH (2026-12-26 04:29 run)
Windsor attaches the "plan does not include data refresh" note to every force_refresh pull, even when its cache had just refreshed by itself. pace.py now checks the rows: if the pull files new snapshots with 0 OLDER and fewer than 3 STALE rows it prints REFRESH REFUSED BUT FRESH ("log these numbers"); only an old copy gets the "keep the last fresh numbers" line.

## ytreplies.py: quota = UNCHECKED (2026-12-26 05:29 run)
When Windsor's daily YouTube read quota is used up, save the error JSON and feed it to ytreplies.py anyway: it prints "YT REPLIES: UNCHECKED" so the log never claims "all answered". Retry reads (visibility check, comments) at the first run after 08:00 UTC. Observed: upload_video still succeeded while reads were blocked, so try a queued upload once.

## elevator scene + `elevator` bed + `ding` / `squeeze2` (2026-12-26 06:29 run, Reel 81 Thirteen)
`elevator` = inside an apartment elevator at night, kid-height, facing brushed-steel doors. ONE source: the fluorescent ceiling panel
(`flick` 0..1 = flicker strength); amber 7-segment floor indicator (`floor` = "12" / "13" / any digits, `skip` 0..1 blanks it on the
skip). Dad side-on in the left foreground: `bags` 1 = a paper grocery bag in each hand (celery), `bags` 0 = his near arm reaches down
and his warm hand covers mine. `myhand` 0..1 (my raised hand, bottom), `grey` 0..1 (a long grey hand sliding in from the empty right
side and wrapping my fingers), `squeeze` 0..1 (two eased pulses at 0.35 / 0.75 s shot-local), `doors` 0..1 (panels part on an unlit
hall with a red EXIT glow), `fig` 0..1 (tall grey shape down the hall). Good hook framing: cam [1.45, 1.55, 0.5, 0.3] = indicator +
doors. Sound: SCENE_AMB elevator = 60/120 Hz motor hum + rumble + LOW fluorescent buzz (180-500 Hz; never the 8-12 kHz ballast whine,
it reads as hiss on phones) + cable whir + CC0 rail creaks, low-passed 2.4 kHz. `ding` = one sine chime (1319 Hz + overtone) + CC0
bell pitched up at shot-local 0.15 s. `squeeze2` = CC0 cloth + soft low impact on the picture's two squeeze pulses.
Hook lesson: 9 of the last 10 hooks were dont-other (weakest hold, 28.6 %); hookvariety.py lists them, so pick a 75+ alternate from
another formula when the streak is long even if dont-other scores a little higher (Thirteen: "other" 83.0 over dont-other 85.6).

## pace.py LEAKY / HOLDS (2026-12-26 07:29 run)
pace.py now also compares a young Reel's average watch with the median first-snapshot average watch of other Reels in the same age bucket: `LEAKY` (avg <= 0.8x median: frame 1 / hook sells, the body loses people; look at 3-8 s of that Reel before reusing its opening) or `HOLDS` (>= 1.3x). First read: Car Wash P1 x2.39 FAST but LEAKY (8.9 s vs 11.2 s), Last Stall P1 LEAKY, Still On? P4 FAST HOLDS (24.9 s vs 12.3 s). Both LEAKY Reels are fresh Part 1s in new locations; series Parts hold.

## sledpath `mimic` (2026-12-26 08:29 run, Still On? Part 7 prepped)
New sledpath param `mimic` (0..1): the risen grey face (needs face + rise) turns into YOURS: skin warms grey -> pink, a cheek flush,
your blue knit hat + cuff ribs + white pompom fade on, the black eye becomes a white eye with a brown iris. Use it with the `mimic`
voice (your own voice, hollow) for "it's become you" beats. Lint note: caption.py counts "which one" as a second ask (answer a
question), so a quoted "Which one of you...?" in a caption makes it REVIEW; quote it as "Which of you...?".

## pace.py ignores 0-view snapshots (2026-12-26 09:29 run)
Windsor reports 0 views for a Reel whose insights haven't arrived yet. Those rows made the 0-1 h bucket median 0, so a healthy 1 h Reel (Still On? P6, 131 v) printed "x0.00 SLOW". Bucket medians now skip 0-view snapshots.

## ALT=<branch dict> for prepped vote branches (2026-12-26 10:29 run)
run.py and stills.py read `ALT=<name of a dict in stories.py>` and swap it in for the STORIES entry with the same slug + part, so a
second vote branch can be voice-checked, stilled and rendered without editing STORIES (e.g. `ALT=SLED7_TELL DRY=1 SHOW_VOICE=1
ONLY=73-still-on PART=7 python3 engine/run.py out`). Prep the losing-side branch next to the main one when a series vote is still
open, with its own hook (hookscore) and caption file (`captions/<slug>-part<K>-<branch>.txt`); if that branch wins, render with ALT
and post that caption (copy it to the main caption name, commit caption + video together so postpack's branch check passes).
First use: Still On? P7 TELL HER branch (SLED7_TELL, hook 81.4, caption detect 88.9 PASS / READY).

## postpack.py: score.md fallback (2026-12-26 11:29 run)
When log.md has no first-comment / YouTube-title draft on a line naming the video, postpack.py now reads `projects/<slug>/score.md` (`First comment (...): "..."` may span lines; `YouTube title: "... #shorts"`) and says where it took them from. Drafts can live only in score.md now.

## rink scene + rink bed (2026-12-26 12:29 run, Reel 82 Push Off)
- New noir scene `rink`: a frozen town pond at night from kid height, Dad skating BACKWARDS in front holding both my mittens. The one
  light (a lamp post) is BEHIND the camera, so it keys Dad's front and throws our shadows forward across the ice: a shadow can carry
  the reveal (param shadow2 = a second, much taller shadow beside mine, its arm on my shadow's shoulder). Other params: grey (long
  grey hand over MY left shoulder from behind, fingers draped down the front, pulsing on SL_TAP so `shoulder_sq` lands on it),
  onehand (Dad's arm eases off my right mitten and round my side), look (Dad's eyes widen and go past me), push (Dad jolts closer),
  spd (blade scratches streaming toward the camera = we glide; 1.8 on the push), lamp. Breath puffs from Dad at 0.8 Hz, snow, haze.
- New `rink` ambience bed (SCENE_AMB rink): pond air + Dad's blade C-cuts every 1.1 s (band 350-1600 Hz, 80 ms attack, nothing near
  the 6-12 kHz hiss zone) + a slower glide under every other stroke + far ice chirps. Spectrogram on Push Off: speech-shaped, no block.
- Lesson (hook framing): a detail at the canvas' right edge (x > 790) is outside a 1.3x hook camera; keep frame-1 proof inside
  x 110-790. Shadows need a LIT surface to read: the warm pool where they fall (glow 0.30) is what makes them visible.
- Lesson (POV arms): long straight sleeves read as red bars when film2's detail beats zoom in; thinner sleeves + elbow crease + cuff.

## run.py setup lint (2026-12-26 13:29 run)
DRY now prints `LINT: setup is N words ... aim <= 18` for a Part 1 when the lines between the hook and the first turn (a line starting Tonight / This year / This time / Last night / Then / But, or a flash shot) run over 18 words (~6 s). pace.py's LEAKY Reels (Car Wash, Last Stall) lose people at 3-8 s, which is the backstory. Push Off P1 trimmed 22 -> 16 setup words (77 -> 71 total), 36.7 -> 34.7 s. A heuristic, not a stop: Still On? P1 (a top-3 Reel) had 19.

## sledpath Part 8: porch in the off view + door / plight / nodad / rmimic (2026-12-26 15:29 run, Still On? Part 8)
The off=1 view (you in the snow, sled ahead) now draws `_sl_porch`, so porch/gma/gwave work there too. New params: `door` (0..1 Grandma's front door opens on warm hall light with a spill glow), `plight` (1..0 windows, porch bulb and door spill fade to dark), `nodad` (Dad + tow rope not drawn = he went inside), `rmimic` (0..1 the rider's turned face warms into YOURS: skin, pink cheek, blue hat + pompom, white eyes with brown irises; needs rturn >= 0.5). Hook card lesson: with the off view the sled face sits at y ~0.5, so card_y 900 covers it; use card_y ~1480 (over the boots).

## wheel scene + wheel bed (2026-12-26 17:29 run, Reel 83 Guess Who)
- New noir scene `wheel`: an open Ferris wheel car stopped at the top of a winter fair, seen from just in front (chairlift's pivot
  model: the car is an RGBA layer rocked about WL_PIV, with a stop-jolt pendulum when top=1). ONE source = firework bursts high
  right on noir._ff_fw's burst clock, colour-keying our faces; fair bulbs far below give a warm under-rim. Tall background
  (CH + WL_EXTRA) is cropped by `rise` (the fair slides down as we climb) and `drop` (camera tilts down past the car's underside
  to long grey arms rising out of the dark, fingers over the tub's lip). Other params: point (Mom's BOTH mittens up, anticipation
  dip + overshoot), mhands (Mom's mittens over my eyes = the ritual), grey (grey forearms hook over the seat back from BEHIND and
  come down to my temples; fingers slide across my eyes one at a time), fw, lamp.
- WL_FW_PHASE = 0.6 s shifts the burst clock so frame 1 and the 1.5 s thumbnail sit inside a bloom; sound.py's `wheel` bed
  subtracts the same phase, so booms still land on the flash frames. Reuse this pattern (one clock, shared by picture + bed) for
  any scene with a periodic light event.
- New `wheel` ambience bed: gusting open-air wind (< 350 Hz), far fair murmur (250-800 Hz swells), CC0 creaks on the car's rock,
  firework booms (55-160 Hz thump + 150-700 Hz harmonics for phones) + crackle tails, low-passed at 3.8 kHz.
- Lessons: forearms that go straight UP over a head read as bunny ears; they must hook over an edge and come back DOWN to the
  target. Pointing hands need x <= ~730 to stay inside a 1.3x hook crop. Long straight grey limbs from the bottom read as stilts:
  thinner, darker, a knobbly elbow, fingers gripping something, and fade them into the dark.

## Camera clamp: a cy tweak that changes nothing (2026-12-26 19:29 run)
film2's camera never shows past the canvas edge: at zoom z the centre is clamped to [1/(2z), 1-1/(2z)] (1.6x => cy max ~0.69). If moving cam cy leaves a still identical, the crop is already clamped and the clipped thing is drawn off the canvas itself: move or resize it in the noir scene instead (First Foot shot 6: fingers re-spaced in `_ff_fingers`).

## cartlot scene + cartlot bed (2026-12-26 21:29 run, Reel 84 Blast Off)
`cartlot` = a snowy supermarket parking lot at night from the kid seat of a shopping cart, facing BACKWARDS at Mom who runs pushing it.
Because we roll backwards, parking lines and lamp posts stream AWAY toward the horizon (the reverse of `rink`). Params: spd (0 stopped,
1 running), yell 0..1 (mouth opens, big breath), look 0..1 (smiling eyes down at me), grey 0..1 (long grey arm up through the bottom
rack, fingers round my left boot, squeeze on CT_SQ), glint 0..1 (two pale eyes under the rack), lamp, mom. Clocks: CT_STEP 0.36 s
(stride bob + boot swing + the bed's CC0 snow footsteps), CT_LAMP 2.2 s (overhead lamp sweep = Mom's key light + arm rim).
Bed `cartlot`: lot wind < 1.2 kHz, wheel rumble with wobble, quiet basket-rattle ticks 700-2200 Hz, CC0 snow footsteps on CT_STEP,
faint 120 Hz lamp buzz (measured RMS -23 dBFS, nothing above ~6 kHz). Drawing lessons: (1) arms drawn inside a same-coloured torso
vanish: push the elbows OUT past the silhouette and give them a rim; (2) an additive lamp glow on a cream hat blows out to white at
phone size: keep hats mid-tone and key glows on faces <= 0.12; (3) with the hook cam at 1.3x/cy 0.62 the card at card_y 330 lands
on the face; the plain coat between face and hands (card_y ~620) is the free zone in a figure-facing-camera framing.

## Lamp sweep soft-knee + breath puffs (2026-12-26 22:29 run, Reel 84 Blast Off)
- A warm key glow stacked on a light face plus a white breath-puff glow on a yell reads as a white blob at phone size. In a scene with a moving key: dim the face fill as key rises (cartlot: up to 24%), soft-knee the face glow above key 0.6, and put breath puffs BELOW the mouth, not over it.

## XDraw + haywagon scene (2026-12-27 00:29 run, Reel 85 Whistle Back)
`XDraw(d, k, px, py, dx, dy)` in noir.py wraps a PIL ImageDraw and scales/moves everything drawn through it about (px, py), widths and corner radii included (line, polygon, ellipse, rectangle, rounded_rectangle, chord, arc). Use it when a figure drawn at full size is too big for the frame: `shapes(img, lambda d: fn(XDraw(d, 0.7, 450, 1060)))` instead of rewriting coordinates. In a scene function you can shadow shapes/glow/add_layer locally (take the originals with globals()[...] - a plain `_shapes = shapes` before a local `def shapes` raises UnboundLocalError).
`haywagon` = tractor + hay wagon in a snowy field at night, POV seated in the hay facing Grandpa's back. Params spd, look, scarf, whistle, wave, hay, grey, lamp; clocks HW_BUMP (0.9 s bumps), HW_POST (fence posts toward camera), HW_SQ. Lesson r1: big flat saturated reds (tractor body/fenders) swallow the frame at phone size: keep vehicle bodies in shadow tones and let the one lantern warm only its side.

## haywagon bed + grandpa_tune (2026-12-27 01:29 run, Reel 85 Whistle Back)
- `haywagon` bed: 14 Hz diesel firing (phones hear it through 70-294 Hz harmonics gated by the firing pulse + a 90-400 Hz exhaust chuff), CC0 wood knocks (-5 st, LP 1.2 kHz order 4) on every HW_BUMP (0.9 s) + a CC0 creak every 3rd bump, CC0 snow footsteps pitched -3..-6 st every 0.22 s as tyre crunch, hay rustle 0.9-2.2 kHz order 4, low wind. 12 s test: bed -25 dB RMS, nothing above ~5 kHz.
- `grandpa_tune` / `grandpa_tune_back`: an original whistled 6-note phrase (G6 A6 B6 D7-flat B6 G6 region, 1.5-2.4 kHz) with vibrato + scoop; the high note is 35 cents flat on purpose. `_back` = from behind: starts 0.35 s, 10% slower, LP 2.2 kHz, a bit quieter. Use the pair whenever a copy of a familiar sound is the scare (same tune, same mistake, wrong place).
- Lesson: periodic band-passed noise with an order-2 filter leaks faint stripes to 7 kHz on the spectrogram; use order 4 for anything repeating every second.

## nightbus scene + nightbus bed + breath_back (2026-12-27 03:29 run, Reel 86 Hold Your Breath)
Scene `nightbus`: camera on the seat in front, looking BACK at our row (me at the window, Mom on the aisle), the empty bus receding
to the rear window. Params tun/puff/mepuff/meyes/eyes/mlook/fog/grey/peek/empty (see the block comment). Lessons: (1) puffed cheeks
only read when the bulges stick out PAST the face outline with a darker rim + blush + a shine; (2) a breath-fog patch reads as a lamp
unless it is grey, has droplets/drips and a brighter edge ring; (3) a hand drawn on top of the person it is NOT touching reads as
touching them: land it on the right shoulder. Bed `nightbus` + sfx `breath_back` share noir.NB_LAMP / NB_BREATH with the picture.

## animcheck.py: 3 s motion test before the full render (2026-12-27 04:29 run)
`[PART=n] python3 engine/animcheck.py <slug> <shot> <outdir> [secs]` renders 3 s of one shot at 30 fps straight from noir.render (~15 s),
prints the brightness curve stats and flags STROBE (frame step > 0.03 on a non-flash shot) or PULSE (swing > 25% of the mean), and saves a
contact sheet (every 6th frame). Use it on the lamp/flicker/motion shots of every new scene after the stills pass and before run.py.
First use: Hold Your Breath #86 shots 2/4/5/6 swing 13-14%, max step <0.01 -> OK.

## run.py resolves a unique ONLY match (2026-12-27 05:29 run)
`ONLY=hold-your-breath` (no Reel number) used to STOP with "Did you mean: ONLY=86-hold-your-breath PART=1". When exactly one slug + part matches (PART narrows it), run.py now prints `ONLY resolved: ...` and carries on; two or more matches (e.g. every Still On? Part) still STOP and list them.

## rowboat scene + lake bed + oar_stroke / oar_drips (2026-12-27 06:29 run, Reel 87 Twenty Strokes)
`rowboat` = Dad rowing a small boat across a night lake, from my seat in the stern looking FORWARD at him (a rower faces backwards, so he
faces me and sees what's behind me; travel is toward his back, home's dock light on the far shore). One source = the oil lantern between
his boots (warm up-light), moon fill. Params row, up, spd, count, stare, lean, wet, lamp, dock; clocks RB_STROKE 1.6 s, RB_SQ. Ripples, the
moon streak and hull-side foam stream toward camera at `spd`, so "oars up but still moving" reads by keeping spd up while up=1.
Lessons r1: (1) oar blades that reach past the frame edge vanish at hook zoom 1.3: when the proof is an object at the sides, keep it
inside x 150-750; (2) a beanie band at eye height reads as a blindfold: keep hat bands >= 0.4 r above the eye line.
Sound: bed `lake` (open-water air, wobbled hull gurgle, laps, one far two-note call, CC0 creaks, LP 3 kHz); sfx `oar_stroke` (plunge +
CC0 oarlock creak + exit splash on RB_STROKE) and `oar_drips` (plips on the picture's drip clock; voicing all 6 drips = ~8/s = rain, so 4 are voiced).

## ALT adds a prepped next Part (2026-12-27 07:29 run, Still On? Part 9 prepped)
run.py, stills.py and (new) animcheck.py read `ALT=<dict>`: if STORIES has that slug + part it is swapped as before, otherwise the dict is
ADDED, so a next Part can be voice-checked, stilled, motion-checked and rendered before it goes into STORIES (e.g. `ALT=SLED9
ONLY=73-still-on PART=9`). Before, ALT on a part not in STORIES did nothing and ONLY then stopped with "no match".

## postpack.py prints IGPARAMS (2026-12-27 08:29 run)
Windsor's instagram create_video_post rejects any key it doesn't know (`media_type: Extra inputs are not permitted` cost a call this run). postpack.py now prints `IGPARAMS create_video_post` (video_url at the video's commit, caption, share_to_feed true, thumb_offset 1500, is_ai_generated false) and `IGCOMMENT create_comment` (media_id placeholder + first comment) as JSON: pass them straight to execute_action, then fill the media id into the comment.

## sledpath dfig / dsmile / dknock + sound door_knock22 (2026-12-27 09:29 run, Still On? Part 9 KNOCK branch)
noir `_sl_dfig` (drawn inside `_sl_porch` after the door spill, off=1 view, needs door >= 0.3): dfig (0..1 the thing with YOUR face
stands in Grandma's open doorway, backlit: snowsuit with shoulders, a hanging arm + your blue mitten, your blue hat + pompom, porch-lit
face, too-wide eyes with pinprick pupils, thin cheek-to-cheek smile, hall rim light; plus grey fingers far too long curled round the
right door frame onto the logs = "not its hands"), dsmile (0..1 the smile widens + the head tilts), dknock (1 = the shut door jolts
and roof snow drops on the SL_KNOCK clock 0.15/0.40/0.95/1.20 s, shot-local). The figure is drawn ~0.8 of door height (bigger than
true scale) so the face reads under a 2.4x+ camera; doorway centre is cam x 0.585, y ~0.39 with porch=1.
sound `door_knock22`: knuckles on a wooden front door, two then two on SL_KNOCK: CC0 impactWood_heavy pitched -2 st, LP 3 kHz, 95 Hz body,
70 ms porch slap-back. Test: peak -5.1 / RMS -18 dBFS, nothing above ~4 kHz. Reusable for any "secret knock on a door" beat.

## run.py setup lint names the words per shot; SETUP=1 (2026-12-27 10:29 run)
The setup lint now prints the words per setup shot (e.g. "shot 1=5, shot 2=8, shot 3=5") so the longest line is the obvious trim.
`DRY=1 SETUP=1 ONLY=<slug> python3 engine/run.py out` prints the count even when it passes. First Foot P1 trimmed 25 -> 18 words with it.

## board.py "close to 2x" line (2026-12-27 11:29 run)
After the "Part 2 due" line, board.py now prints `close to 2x (prep the next Part, re-check next run)` for Reels at 75-99% of the 2x-median line that have no posted next Part, tagged `[next Part rendered]` when videos/...-partK+1.mp4 is already on disk. First read: Still On? P8 409 v (90% of 452) [P9 rendered], Car Wash P1 368 v (81%). Use it to prep a Part 2 script/stills before the Reel crosses the line instead of after.

## laundromat scene + laundromat bed + dryer_knock2 (2026-12-27 12:29 run, Reel 88 Dryer Six)
New noir scene `laundromat` (Mom folding at a table, dryer wall 1-6 behind her, six bottom-right never occluded). Params fold / spin /
knock (door jolt on LD_KNOCK 0.20/0.46 of each 1.6 s) / hand (grey palm on six's glass in my striped pajama sleeve) / stop (six's drum
slows, clothes slump, its lamp dies) / mknock (Mom knuckles six: the ritual) / flick (tube flicker) / mom. New helper `_ld_clip()` =
shapes() clipped to a circle, for anything INSIDE a round window (portholes, washers, clocks) - reuse it. Sound: `laundromat` bed and
`dryer_knock2` sfx on the same clock (see sound.py comments; 12 s test clean). Stills r1 lesson: a pale towel/pile under the tube
blows out to a white slab after film2's bloom: keep cloth under the tube at <= ~180 grey.

## Laundromat hand r3 + cloth towel (2026-12-27 13:29 run)
noir laundromat: Mom's towel is now a cloth (top edge sags between her hands, hem bows + swings on the fold clock, fold shadows, near
corner flips up on the lift) instead of a flat slab. The grey hand in dryer six is drawn with a new local `finger(p0, ang, L, w0, w1,
bend)` helper: one smooth tapered shape (6 sub-segments with round joints, slight curl, knuckle creases, pale pad + dark nail cap), so
it reads as long thin fingers instead of a glove or robot segments, and every tip stays inside the glass. A breath-fog patch swells and
fades on the glass above the fingers (2.4 s clock). Reuse the finger pattern for any grey hand that must read at phone size.

## postpack.py: branch-aware first comment + title (2026-12-27 14:29 run)
Still On? P9 had drafts for two vote branches in score.md (TURN AROUND, rendered; KNOCK, written later). "Last mention wins" printed the
KNOCK first comment + YouTube title for the TURN AROUND render (caught by hand before posting). postpack.py now collects every first-comment
and title draft (log.md, then score.md) in order and keeps the LAST first comment that names BOTH vote options of the caption's line 1
("Comment one word: ANSWER IT or KICK IT"), printing `BRANCH PICK` when that changes the pick; the title is the YouTube title written
closest to it (ties go to the one just before). No draft naming both options = `BRANCH MISMATCH`, NOT READY. Write each branch's title
line directly above its first-comment line in score.md.
Also (same run): ffmpeg's `alimiter` has `level=true` by default = automatic make-up gain, so "-1 dB + alimiter" on Dryer Six raised the
true peak (-0.5 -> -0.3 dBFS, -15.3 -> -14.8 LUFS). For a peak trim always write `volume=-1.5dB,alimiter=limit=0.79:level=disabled`
(Dryer Six: -16.4 LUFS / true peak -2.1 dBFS).

## snowmobile scene + snowmobile bed (2026-12-27 15:29 run, Reel 89 Hold Tight)
noir `snowmobile` (sc_snowmobile): hood-mounted camera looking BACK at Grandpa driving (red buffalo-check cap with ear flaps, canvas
coat, white beard, leather gloves on the bars) and me over his right shoulder (blue beanie, red mittens locked round his waist, navy
sleeves at his flanks). Lake streaks + the pressure crack stream AWAY from camera toward the treeline; the crack passes under us on
SM_CRACK 2.4 s (shot-local 0.10 s) = bump + Grandpa's shout; my squeeze at 0.35 / 0.75 s = sound `squeeze2`; the grey arm squeezes on
0.30 / 0.62 every 1.2 s = `shoulder_sq`. Params speed, shout, sq, grey (thin grey body behind me + forearm over my shoulder with curled
fingers + a second arm low), peek (grey face rises behind my head, pinprick eyes, mouth at my ear, breath puffs), fake (Grandpa's skin
greys, dark sockets with pinpricks, too-wide smile), lamp (headlight bounce = warm uplight on both faces). Render ~0.15 s/frame.
sound `snowmobile` bed: two-stroke ~95 Hz via 190-600 Hz harmonics (LP 700), 12 Hz track clatter on a 150-500 Hz band, low wind + gust
band, quiet spray band, CC0 impactSoft_heavy -6 st thunk on the crack clock. 12 s test: peak -11.3 / RMS -23.2 dBFS, phone RMS -28.4,
clipping 0, spectrogram fades above ~2 kHz (no hiss block). SCENE_AMB snowmobile -> snowmobile (laundromat entry added too).
Known next fix: the plaid cap still reads a little like a grate at hook zoom; try filled check blocks.

## snowmobile cap check + SM_KEEP (2026-12-27 16:29 run, Reel 89 Hold Tight)
`_sm_cap_check(d, chord_box, r)`: Grandpa's buffalo-check cap = big translucent dark stripe sets (vertical + horizontal, cell r*0.42,
crossing = darkest) drawn on a small RGBA tile and pasted through a chord mask (`d._image.paste`), so the pattern never spills past the
cap edge. Tried first: thin lines (read like a grate at hook zoom) and small filled squares tested inside the ellipse (read like a
pixel-mosaic censor blur). Reuse the mask-paste trick for any patterned cloth on a curved shape. SM_KEEP narrowed to 660 px wide: a
keep box wider than CW/zoom (900/1.36 = 662) triggers KEEP WARN and caps the hook zoom below the 1.3+ rule.

## run.py length note (2026-12-27 17:29 run)
run.py now adds an advisory LINT line when the estimated length (narration + end card) is over 33 s (LEN_MAX env overrides):
board.py's 24 h+ buckets (n=63) show <=33 s Reels at ~254 views / 38% hold vs ~193 v / 32% at 34-40 s and ~155 v / 31% over 40 s,
and the top 3 run 30 s vs 35 s for the bottom 3. It names the longest spoken line so the trim is obvious. Not a STOP.

## postlog.py --story (2026-12-27 18:29 run)
`python3 engine/postlog.py --story <NN-name-partK or stories/...-teaser> "<Title Part K>" <story_media_id> <raw_sha> [--when HH:MM] [--dry]` writes the Story log line in one format slot.py parses ("full N.N s Reel, no teaser needed" from ffprobe, or "teaser" for stories/ files). Refuses a story media id already logged and any second STORY line within 6 h, so two overlapping runs can't both post/log the same Story slot. Run `python3 engine/slot.py` first: it says whether the Story window is still open.

## footbridge scene + clock voice fix + steps lint (2026-12-27 19:29 run, Reel 90 Thirteen Lamps)
- New noir scene `footbridge`: POV walking a long wooden footbridge over a frozen river at night. Deck seams, balusters and sodium
  lamps (both sides) are projected from metres (FB_F 1125 px, eye 1.6 m, lamps every 6 m) and stream toward camera at walking pace with
  a 0.62 s step bob. Params: walk, near (index of the nearest lamp ahead), z1 (its distance, m), plates (green enamel plates with the
  lamp's NUMBER on the right posts, readable when near), home (warm windows at the far end; 0 = endless), dad (Dad ahead, back to us,
  towing a sled), shadow2 (a second, taller shadow beside mine from the lamp behind me), flick, view="watch" (LCD wrist watch, clock ->
  clock2 at jump with a glitch flicker, Indiglo spill). ~0.1-0.3 s/frame (sky/banks/river cached). SCENE_AMB footbridge -> snowpath.
  Reusable for any "count the X" / missing-time / endless-path story (change the plates).
- voice.py `_numbers`: the clock regex's optional `\s*` ate the space after a bare time, so "9:40 to 3:12" became "nine fortyto three
  twelve" (run.py STOPPED on "fortyto"). The space is now part of the optional AM/PM group. Any older story with "H:MM word" was
  affected only if no AM/PM followed; DRY now reads them right.
- run.py names lint: recorded footsteps dispatch on name.startswith("steps"), which the name/tuple patterns missed, so DRY warned that
  steps_snow etc. "play nothing". The lint now adds every quoted steps_* name from sound.py.

## footbridge shadows r3 (2026-12-27 20:29 run, Reel 90 Thirteen Lamps)
The two lamp-cast shadows on the footbridge deck (mine alpha 0.55 / the tall second one 0.62) read as faint smudges at phone size in
the r2 stills, and the second shadow IS the monster. r3: mine 0.74 (blur 5), the second 0.84 * shadow2 (blur 4). Hookframe still OK
(card 0.06 / below 0.53 / loop 0.071). Rule of thumb for any "only its shadow is seen" monster: the shadow needs ~0.8 alpha on a
mid-tone surface, or it disappears under grain + the hush grade.

## ytreplies.py PRE-HISTORY (2026-12-27 21:29 run)
Windsor's action history holds only the newest 100 actions (now back to ~Dec 11 21:32). A comment older than that window whose author has another comment within 2 h that IS answered prints `PRE-HISTORY ... likely answered under an old handle` instead of TODO (first case: @Youtubee-r8u = the old Shrek-q7x, "Turn" on Lullaby P2, answered 2026-12-11 21:3x). Read log.md for that day, then log `YT reply <id>` so it never comes back; never reply twice.

## replies.py merges several comment pulls (2026-12-27 22:29 run)
Windsor caches each date range separately: this run the last_7dT comment pull was 22 h old but the last_3dT pull was 2 h old (force_refresh is refused on our plan; the shorter range is simply fresher). `python3 engine/replies.py igc7d.json igc3d.json` merges them by comment_id and reports the freshest cache age. Pull BOTH every run (7dT for older threads, 3dT for the new Reels). Username override is now any non-.json argument.

## replies.py takes Windsor's saved .txt pulls (2026-12-27 23:29 run)
Windsor's `_save_result_to_file` writes `toolu_*.txt`, and replies.py treated every non-.json argument as a username override, so it read stdin and crashed (JSONDecodeError). Any argument that is an existing file is now a pull; only a non-file argument is a username. board.py/pace.py already took any path.

## hotelpool scene + pool bed + swim sfx (2026-12-28 00:29 run, Reel 91 Marco)
`hotelpool` = a hotel's indoor pool after dark from MY eyes, chest-deep in the shallow end, looking down to the deep end. One source:
underwater side lights (HP_LIGHTS / HP_ON; `lights` < 1 kills all but the near-left + far-right, `flick` stutters the far one), their
light thrown up as a moving, patchy caustic net (`_hp_caustic`) on the far wall. Params: dz/dx (Dad down the pool), call (mouth),
away (0 = faces me eyes SHUT with hands out searching, 1 = back of head front-crawling), swim, it (grey head with only its eyes above
the water between DEEP and 9 FT; eyes must sit ABOVE the waterline mask, r2 fix), view "deep" (looking straight down: floor tiles,
lane line, the one light, `bottom` = something long lying face up with floating hair, `look` rolls its pupils up, `dadlegs`).
Bed `pool` (SCENE_AMB hotelpool): air handler + quiet 120 Hz, gutter gurgle, laps, tiled-room drip echo; LP 3 kHz.
New sfx `swim`: 4 soft strokes 0.55 s apart, band 300-1800 Hz, LP 2.8 kHz. Use it instead of `splash` under narration: the old
`splash` (one 1.8 s full-band burst) measured HOT at -0.3 dB and painted a solid broadband block to 12 kHz on the spectrogram (r1).

## pace.py re-run guard (2026-12-28 01:29 run)
Running pace.py twice in one run (it had no `--dry`; that flag was silently ignored) filed every young Reel twice at the same age, and the second run compared against the rows it had just written, so every PLATEAU read STALE and printed a false "cache looks old" TIP. Now rows filed less than 30 min ago are treated as this run's own: they are left out of the "earlier pull" comparisons, a Reel already filed in that window is not filed again (`RE-RUN: n Reel(s) already filed`), and `--dry` works like `--no-write`. Re-running pace.py in the same run is now safe and prints the same reads.

## yardtent scene + yardtent bed (2026-12-28 03:29 run, Reel 92 Blink Back)
`yardtent` = POV lying in a dome tent in our own snowy backyard at night, looking out the open door arch at the house. ONE warm
source: the kitchen window (YT_KW), whose light falls in a trapezoid over the snow and rims Mom's cheek. Params: kitchen (level),
blinks (0/2/3 off-on blinks, 0.25 s each, every 0.5 s from `bt`, default 0.35 s shot-local), who + wave (a too-tall black
silhouette in the window, long arm waving), door (back door swings out, two pale eye-glints in the dark gap from door 0.35),
prints (fresh footprints toward the tent), mom / snore (Mom asleep in a red mummy bag, bottom left, breath puffs), torch / beam /
myblinks (my mitten + flashlight bottom right), flap (wind in the nylon). Reusable for any "a signal from the house" / camp-out story.
Bed `yardtent` (SCENE_AMB yardtent): still air + far furnace hum, nylon flutter in gusts, Mom's slow breathing, snow sliding off the fly; LP 3 kHz.
Lessons: (1) stills.py renders every shot at `_tl` = 1.0 s, so a timed event (blink, flicker) that is "off" at 1.0 s makes the still
look broken: check the still time before redrawing. (2) Draw the window glow BEFORE a silhouette, or the additive glow turns the
black figure orange and it stops reading at phone size. (3) Timed events inside one story shot can split across film2's auto-cut
sub-shots; use `bt` to put the blink on the spoken word.

## tollbooth scene + tollidle bed + hookvariety asleep-but fix (2026-12-28 04:29 run)
`tollbooth` = back seat of our car at a highway toll booth, snowy night. One source: sodium lamps under the canopy (upper left).
Params: arm (toll lady's hand), reach (Mom's arm out), twin / wave (the Dad copy driving the car behind, inside the rear-view
mirror TB_MIR, drawn as its own layer in 0..1 colour space and mirror-flipped), behind / hi (its headlights, hi = two high-beam
flashes), gate (barrier up), snore (Dad's breath), look (Mom turns to the mirror). Hook framing that reads at phone size:
cam [1.6, 1.66, 0.5, 0.33] + card_y 1560. Bed `tollidle` (SCENE_AMB tollbooth): idle engine 50-200 Hz with lope, heater fan
300-1100 Hz, 120 Hz sodium buzz, one passing truck; low-passed 2.5 kHz. hookvariety.py: dont-asleep-but now allows up to 24
chars between "asleep" and ", but" ("Mom's asleep beside you, but").

## pace.py: any Reel that grew proves a fresh pull (2026-12-28 05:29 run)
`young_grew` only counted Reels under 12 h. Right after a new post the only under-12 h Reels are 0-3 h old (often TOO FRESH / not yet snapshotted), so ten flat 21-45 h Reels printed STALE and a "cache looks old" TIP next to cache_age 0.0 h, although 18-24 h Reels in the same pull had grown. Any Reel that reads higher than its last filed snapshot now counts; the flat old ones print PLATEAU and no TIP.

## pace.py: flat 6 h+ Reels are PLATEAU when others grew (2026-12-28 06:29 run)
The 20 h floor for PLATEAU still printed 4 STALE rows + the "cache looks old" TIP next to cache_age 0.0 h while Marco (1 h) and Thirteen Lamps (4 h) grew in the same pull; Hold Tight (7 h) had sat at 130 v since 2 h and Dryer Six (10 h) at 135 v since 7 h, a real overnight stall. A Reel 6 h+ old that has been flat for 2 h+ in a pull where another Reel grew now prints PLATEAU; under 6 h, or flat for under 2 h, stays STALE. This pull: 4 STALE -> 2, no false TIP.

## pace.py 24 h PROJECTION for FAST young Reels (2026-12-28 07:29 run)
`python3 engine/pace.py ig.json --two-x N` (N = board.py's "2x =" line). A young Reel (<20 h) reading x1.5+ FAST now prints
`PROJECTION ~V v at 24 h (low L ...)`: V = its views times the median growth earlier Reels made from the same age bucket to their
best 20-48 h snapshot; L uses the low quartile. Backtest on 7 Reels (2-3 h -> 24 h): the median projection missed by 0.3x-2.5x
both ways (Car Wash 220 v at 2 h -> projected 920, got 369), so only "even the low case crosses 2x" says PREP PART 2 SCORE NOW;
median-only crossing says MAYBE (write the Part 2 premise, not the full score). First use: Marco P1 ~765 (low 428) vs 462 = MAYBE
-> projects/94-marco-part2/premise.md.

## hotelpool `twin` + `ripa` (2026-12-28 08:29 run, Marco Part 2)
`hotelpool` can now show a second Dad: `twin` 0..1 fades a copy up at `tz`/`tx` (facing me, eyes shut, `tcall` = its Marco mouth),
drawn with a 0.37 s phase offset so the two heads never bob together, and with NO wake rings (`_nowake`), which is the story's tell.
`ripa` (default 0.35) sets the wake-ring opacity and line weight; 0.85 makes the rings read at phone size next to a flat-water twin.
Framing that keeps both Dads clear of a bottom card: cam y 0.60 + card_y 1600 + keep (180, 640, 720, 980). Lesson: cam y 0.50 at
zoom 1.6+ leaves the swimmers at the bottom edge (r1 "BOTH CALLING MARCO" showed one head), so swimmer close-ups need y ~0.60.

## pace.py SLOWING (2026-12-28 09:29 run)
At 09:29 three 7-19 h Reels flat for only ~1 h (overnight in Hawaii) printed STALE and the "cache looks old" TIP while Marco (4 h) and Blink Back (1 h) grew in the same pull; the force_refresh last_3dT re-pull the TIP asked for came back identical with the plan note. A Reel 6 h+ old that is flat for under 2 h in a pull where others grew now prints `SLOWING (... re-check next run)`: not filed, not counted toward the TIP. The TIP now says to try force_refresh once and keep the numbers if it answers with the plan note.

## drivethru scene + drivethru bed + speaker sfx (2026-12-28 10:29 run, Reel 94 Drive-Thru)
`drivethru` = back seat of our car at a burger drive-thru speaker on a snowy night, looking forward-left past Mom (driver seat, profile
facing the window). ONE source: the back-lit menu board in her window (DT_BOARD), rim-lighting the left of her face; the speaker post's
red LED (DT_LED) is the only accent. Params: board, flick, speak (LED blinks per syllable on the shot clock + eased red sound rings out
of the grille), mouth (0 = lips pressed, 8 px so it reads at phone size), lean, point, throat, scarf, wide, warm (memory grade), moon (the
crescent "moon cookie" tile lights gold). view "mirror" = rear-view-mirror close-up of her eyes over a scarf; view "floor" = the dark
gap under the front seat, `fingers` 0..1 = three grey fingers curl out over the mat with overshoot, eye-glints from 0.6.
Bed `drivethru` (SCENE_AMB drivethru): tollidle's idle engine + softer fan + 120/240 Hz menu-board ballast + the car ahead creeping once; LP 2.5 kHz.
New sfx `speaker`: relay click, 1.1 s of 300-3000 Hz crackle gated in syllable-sized bursts, click off (UNDER the narration).
Lesson: write "drive-through" in narration text (the series badge can keep "DRIVE-THRU"); thin 24 px fingers read as sticks at phone size, 38 px + a curl reads as a hand.

## pace.py: last_2dT fallback for a stale cache (2026-12-28 11:29 run)
Windsor keeps one cache entry per date_preset. At 11:29 the last_3dT pull was 4 h old (11 STALE, 3 OLDER) and force_refresh answered with the plan note, but the same fields with `date_preset: last_2dT` came back fresh (empty cache_age, Marco 289 -> 291, Blink Back 171 -> 189). pace.py's stale-cache TIP now says to do that. last_2dT covers every Reel pace.py still files (< ~48 h); use 14dT only for the leaderboard.

## piano scene + piano3 / hum4 sfx (2026-12-28 12:29 run, Reel 95 Goodnight Notes)
New noir scene `piano` (SCENE_AMB -> `house`): living room at 2 AM seen from the couch; upright piano + brass lamp (the one source), Mom asleep on the cushion in the
foreground. Params lamp, play (warm memory: Mom at the bench, couch empty), keys3 (three keys sink at shot-local PN_NOTE_T = 0.10 / 0.70 / 1.30 s, each with a dark
slot + warm glow), ring (sound rings from each sunk key), lid, fingers, glint, breathe, warm; views "keys" (keyboard close) and "lid" (lid gap close, strings, glints,
fingers curling over the lip). New sfx: `piano3` = code-made piano notes from 8 inharmonic string partials (f_n = n f sqrt(1 + 0.0004 n^2), 2-string beat, hammer
thump; reusable for any piano/music-box-free key sound, notes E4 G4 C5 on the PN_NOTE_T frames) and `hum4` = a muffled nasal hum (formant-filtered harmonics on B3,
late vibrato, low-passed 1.4 kHz) + sympathetic string ring.

### postpack hook/title check (2026-12-28 14:29 run)
`python3 engine/postpack.py <slug>` now looks up the rendered story dict (stories.py, slug + part) and compares its spoken hook with the YouTube title it found. If fewer than 95% of words match in either direction it prints `TITLE != RENDERED HOOK` and a `SUGGESTED TITLE` built from the hook. Use the suggested title when the hook was trimmed at render time (score.md often keeps the pre-trim title).

## lanes scene + alley bed + ballroll / return_clunk sfx (2026-12-28 15:29 run, Reel 96 Strike)
`lanes` = the STARLITE bowling alley after closing, lane nine. ONE source: the warm strip light over the approach; `_LN_CACHE["dk"]` darkens the
lane AFTER the lights are added (lit only near the foul line, black at the pin end; multiplying before the light layers left the far lane lit).
Default view "approach": red ball on the return rack (LN_BALL, r 130) + Grandpa (LN_GP; cardigan, white hair, rental shoes in hand), neon
"STARLITE" text sign (DejaVu Sans Bold, stutters). Params light, flick, fingers, flex, held (memory: ball at his lips + breath puff), look, warm,
eyes (two pale eyes low in the black pin end). view "lane": `roll` 0..1 = ball rolls away fast-then-slowing, shrinking, swallowed by the black.
view "return": `rise` 0..1 ball pushes up through the rubber flap strips with overshoot, `rumble` shakes the hood.
Fingers lesson: fingers drawn as straight segments rising out of holes read as a robot claw; fingers that leave the hole and HUG the sphere
(points on a radius ~1.0-1.2 r sweeping away from the top, dark outline pass + taper + nail + sheen) read as a hand gripping from inside.
Bed `alley` (SCENE_AMB lanes): hall air < 220 Hz + 250-900 Hz wash, 120/240/360 Hz ballast, neon buzz gated on the picture's stutter, one far
pinsetter churn; LP 2.4 kHz. Sfx `ballroll` (receding 40-260 Hz roll + saturated 140-500 Hz copy, seam ticks slowing, NO crash) and
`return_clunk` (belt rumble swell 1.4 s + CC0 kenney impactSoft_heavy -4 st + metalClick -5 st on the rails).

## garage scene + driveway bed (2026-12-28 18:29 run, Reel 97 Shadow Dog)
`garage` = back seat of our car in the driveway, one source = our headlights on the white garage door, light snow. Params: lights, flick,
dad (memory: Dad in the beams, back to us, hands up, his own shadow on the door), dog (hand-shadow dog: ears, snout, lit eye-gap, forearm
running down toward the car), mouth, blink, turn (snout foreshortens toward us), reach (Mom's hand to the light switch), warm. view "door"
= close on the door panels with the dog at 2.1x. Reuses the tollbooth car cabin (`_tb_static()["cab"]`). Bed `driveway` = idling engine
+ heater + snow gusts, low-passed 2.4 kHz. voice.py EXTRA: makes/takes/wakes/bakes (were GUESSED via the suffix path).

## firepit scene + firepit bed + grandpa_mimic voice (2026-12-28 21:29 run, Reel 98 Fire Pit)
`firepit` = our backyard fire pit on a snowy night from my log seat; one source = the fire (warm from below, falloff mask `lit`).
Params: fire, lean (flames + smoke + embers bend toward the trees; flame tongues curve: mid-body follows the tip, a straight tip shift
cut a hard vertical edge), flare (pinecone burst), talk / mopen / look / hands (Grandpa), thing + eyes (a too-tall pale shape between
the pines; lower body fades into the dark: darkening a whole pixel column left a visible band), warm. view "trees" = close on the trunks
(blue haze behind them so black trunks read; warm rim on the fire side). Pines = solid core + overlapping tiers (separate tiers read as
floating chevrons). Bed `firepit` = outdoor fire crackle clusters + pops, lighter roar than the hearth, pine-wind swell, LP 4.8 kHz.
voice.py `grandpa_mimic` = the grandpa blend slowed, thinned (HP 170) + the mimic comb + a 140 ms outdoor slap (far, between trees).

## hookvariety dont-away places (2026-12-29 00:29 run)
`dont-away` now also matches "out front / out back / downstairs / next door / in the car" after "'s / is", so hooks like
"Don't open your cellar. Dad's out front, but..." are counted in the best-hold formula instead of falling into dont-other.

## pond scene (2026-12-29 07:29 run, Reel 100 Whip)
`pond` = crack-the-whip on a frozen pond in the woods, POV from the last skater. ONE source: the warming hut's string bulbs + window (left bg),
warm streak across the ice toward camera. Chain on a DIAGONAL (far = small, upper right) so each skater reads; a cluster at similar depths did not.
Params whip, look, call (Nora), crack, hand, under, hut, warm. `_pd_kid` = reusable kid-from-behind skater (scale s, alternating push stride,
trailing scarf, optional braid, head turn + mouth). Hand-grip lesson (same as the lanes fingers): a grey "hand" drawn as a blob on a mitten reads as a
glove; a palm that CUPS the object's underside + four long fingers that arc OVER the top and come down the far side (knuckle crease + dark nails)
+ a thumb up the near side reads as a hand holding on. Don't draw a dark "lip" rectangle over an arm's root: the hole itself hides the root.
Sleeves from the frame edge: taper (fat near camera, thin at the wrist), never a constant-width tube. SCENE_AMB pond -> rink.

### Voice: generic noun/verb pick (2026-12-29 08:45 UTC)
voice.py `_pos_guess`: ~300 lexicon words carry a VERB, NOUN or ADJ reading beside DEFAULT (separate, estimate, house, moped, contract,
conduct, alternate, graduate, deliberate...). Before, every one of them used DEFAULT whatever the sentence ("Separate the cards" = SEP-rit,
"They house us" = hows, "He moped" = the bike, "a rough estimate" = the verb). Now: after an auxiliary/subject/"and/then/not", or
sentence-initial before a determiner -> VERB (falls back to DEFAULT when DEFAULT is the verb); after a determiner/"rough/first/new..."
-> NOUN/ADJ; after "so/very/is/was" -> ADJ. Words with their own rule (read, close, live, tear, wind, lead, does, use, excuse, bow,
row...) are skipped via HETERO_HANDLED. voice_audit.py over every story: zero changes to existing lines (no regressions).

### Voice: clause-final particles get stress (2026-12-29 09:45 UTC)
voice.py `CLAUSE_PARTICLES` (in/on/up/down/off/out/through/by/over/back/along/inside/outside): when one ENDS a clause (before
punctuation, "…" or the end of the line) and has no primary stress, it gets it. The dictionary gave the weak function-word reading,
so vote lines swallowed their key word: "Do I let it in… or keep it shut?" said "lˈɛt ɪt ɪn" (now "ˈɪn"), "Hold on." "hˌɔld ˌɔn",
"Lie down." "dˌWn". "in the house" / "on the bed" (mid-clause) unchanged. Before/after phoneme diff over every story: 95 lines,
all particle-final; no other change.

### Voice: "-ies" / "-ied" no longer double the vowel (2026-12-29 10:45 UTC)
voice.py SUFFIX: a word missing from the dictionary that ends in -ies/-ied is built from its -y base, whose phonemes already end in
the i/I sound, and the old rule added "iz"/"id" on top: "carries" kˈɛɹiiz, "tries" tɹˈIiz, "puppies" pˈʌpiiz, "candies" kˈændiiz
(the Whiteout "buries" fix in EXTRA was one case of this). `_ies()` now adds only z/d after a final i or I (kˈɛɹiz, tɹˈIz, kˈɛɹid,
dɹˈId). Before/after phoneme dump over every story: no existing line changed (those words were in the dictionary); voice_test 24/24.

## shoulders scene (2026-12-29 11:29, Reel 101 Duck)
- POV on a parent's shoulders: world drawn in one-point perspective (SH_VP), then the camera (bob/duck/look/roll) is ONE cv2.warpAffine over the whole world layer, and the FG (Dad's head + my mittens) is drawn after the warp so it stays glued to the camera. Cheaper and steadier than moving every element.
- Fingers that read as fingers at phone size: tapered segments (thick at the knuckle, thin at the tip), a light top-edge highlight, knuckle bumps + two crease lines, a triangular dark nail, and a curl-in at the tip. Straight even-width lines read as pipes (r0).
- A light source must be IN frame in the shot that names it: r0 put the nightlight below the screen at walk=1.
- "follow" uses stepped easing: k = 4*follow, floor + eio_(frac), so the creep lands one knuckle at a time instead of a constant slide.

### Over-explain lint (2026-12-29 12:29 UTC)
run.py now flags a lowercase content word (not a name, not a stopword) spoken in 3+ body lines (hook and vote line excluded): the beat is explained twice. Found on Duck P1 ("Duck!" / "At my door, he says duck." / "Dad said duck..." -> merged into "Every night, Dad carries me up to bed, and at my door..." + "Duck!"). Over the last ~40 stories it hits 6, including the two weakest holds this week (Wave Back "toll" x3, Fire Pit "tree" x3). Advisory only: merge or cut one of the named lines.

### holdfit.py: story features vs average watch (2026-12-29 13:29 UTC)
`python3 engine/holdfit.py ig14.json` joins every posted story dict (via youtube_queue.md media ids) with Instagram avg watch + views (24 h+ old) and prints a Spearman rho per feature (words, setup words before the flash, flash position, shots, hook/card words, a spoken character line, voice-mimic twist, sequel) plus median hold per hook formula. First read (n=75): sequels hold longer (rho +0.31; parts 2+ are 41% of the top half vs 13% of the bottom); longer setup and a later flash go with FEWER views (rho_v -0.30 / -0.34); voice mimic slightly worse (14% of top half vs 29% of bottom); only-knows hooks hold best (13.3 s median, n=11), dont-away pulls the most views (308 v median, n=7) but holds least. |rho| < 0.25 = noise. Use: keep setup short and the flash before 50%, prefer a seen impossibility over a copied voice, keep a serial running.

## icepool scene (2026-12-29 14:29 run, Marco Part 4)
`icepool` = the lodge's outdoor pool, frozen, snow falling. view "wide" (from the deck: lodge wall, amber sconce over the side door = the one source, warm streak on the ice, frozen lane rope, ladder rails FG) or "down" (straight down through the ice at my toes: bubbles, old cracks, tile grid far below, a face pressed up from below). Params: walk, hand (cold grey hand around mine, FG), face, eyes, palms (splayed hands flat beside the face), knock (shot-local second; double knock 0.55 s apart = sound.py `ice_thump` at +0.30/+0.85, so pass knock=0.30 with sfx ice_thump; frost ring + snow jump on each), crack, breath. SCENE_AMB icepool -> ice. Faces under ice: draw sharp, then blur 7-17 px and add a cold haze glow; at 5 px it read as a sticker on top of the ice.

## Caption location lint (2026-12-29 15:29)
Captions live in workshop/captions/ (prepost.py --post reads only there; log.md's "captions/NN-..." means workshop/captions/). run.py's vote lint now also looks in the repo-root captions/, and if the caption is there it lints it and tells you to move it (DRY: LINT, render: STOP).

## crossing scene (2026-12-29 16:29, Reel 102 Feet Up)
`crossing` = front bench of Grandpa's pickup at a railroad crossing at night, freight passing behind the gate. One source: red flashers (noir._cr_flash, 1.05 Hz alternating L/R with an incandescent rise/tail). Params: train, gate, warm (memory grade, flashers off), yell, look, grip, mine (my mittens on the headliner), feet (boots on the dash), extra (long grey hands pressed on the headliner, arms from behind us at the top edge, ring on one), creep, mface (Grandpa's face in the mirror). `_cr_hand` draws a jointed palm-pressed hand (3-segment fingers, knuckles, dark nails; sgn=+1 = fingers point forward/down-frame). Sound: amb `crossing` (engine + crossing bell on the flasher clock + freight rumble + wheel clacks on the picture's car clock, LP 3 kHz); sfx `roof_press` (CC0 soft impact -6 st LP 900 + CC0 light glass -9 st LP 1.8 kHz + felt drag). SCENE_AMB crossing -> crossing.

## postpack fit_title (2026-12-29 17:29 run)
Duck's YouTube title came out 71 chars and was trimmed by hand mid-post. postpack.py now has `fit_title()`: meaning-keeping
shortenings applied one at a time (X is -> X's, are not -> aren't, "'s holding" -> "holds", "'s <verb>ing" -> "<verb>s",
". " -> ", ") until title + " #shorts" < 70; prints `FITTED TITLE` under BAD TITLE and uses it for SUGGESTED TITLE when the
rendered hook is too long. Returns None (trim by hand) when contractions are not enough (Feet Up's 80-char hook).

## firstfoot fingers r4 (2026-12-29 18:29 run)
`_ff_fingers` used even-width strokes that read as grey pipes in stills r3 (same failure the shoulders scene fixed). Now: `_pw_taper`
phalanges (40 -> 24 px outline, 31 -> 16 px fill), knuckle bumps with two crease lines, a pointed dark nail on the curled tip, and a
firework-coloured top-edge rim (add_layer 0.45 * fl). Stepped creep: phalanx i grows only after phalanx i-1 is out (floor + eased
fraction of 3 * fingers), so they slide out one knuckle at a time. ~25% longer so the hand reads at phone size. Rule: any "long grey
fingers" in a scene should go through `_pw_taper` + knuckles + nail, never a single-width line.

## holds.csv refresh + stale warning (2026-12-29 19:29 run)
holds.csv had not been updated since 12-24, so hookvariety's HOLD CHECK judged new hooks on old numbers. Added Reels 86-100 (+ Marco
P1-P3) from the IG pull. Result (avg watch % of length): dont-away 37.6 % (n=6), dont-asleep-but 35.8 % (n=18), only-knows 31.5 %,
dont-other 29.7 % (n=16). Plainly: when the trusted person is AWAY/ASLEEP the Reel holds ~6-8 pts better than when they are right
there (Duck 5.9 s, Fire Pit 7.4, Dryer Six 7.4 were all "present"). hookvariety now prints STALE holds.csv when the newest as_of is
2+ days old: append each run's IG avg watch (slug,part,views,avg_watch_s,date) whenever a Reel has 24 h of data.
Negative result, same run: frame-1 luminance mean / contrast / bright-pixel share of 18 recent Reels vs IG avg watch: r = -0.05 /
-0.11 / -0.10. Brightness of the first frame is NOT what drives early hold; the hook formula is.

## hearcheck re-hears a dropped word alone (2026-12-29 19:29 run)
Whisper dropped "feet" from "...from the back seat. Feet down... or keep them up?" in the joined narration, although the line alone
transcribes as "feet down, or keep them up". hearcheck.py now re-transcribes the line that owns any missing/replaced word on its own
(0.5 s padding); if every word is heard there it prints NOTE (whisper context drop) instead of FAIL. Real voice errors still FAIL.

### escalator scene + mall amb (2026-12-29 20:29, Reel 103 High Five)
`escalator` = POV from the up escalator in a mall after closing. One source: the lit bookstore on the ground floor (lower right) with Mom at the register (`mom`, `count`, `momlook`); the down escalator runs parallel beyond my black handrail; the figure (`fig`, `down`, `hand`, `stretch`) has a pale face + too-wide smile (a dark silhouette head vanishes on a dark set: give faces a value), arm reaches DOWN toward the camera; `lights` 1->0 switches the 4 ceiling rows off far-first; `warm` = memory (real Mom on the escalator, lights on); `view="close"` = DANA name tag + grey palm (forearm from its side, under the tag). Amb `mall` (SCENE_AMB escalator): motor 50/100 Hz, comb clacks 0.42 s, HVAC bed, far grate rattle, LP 2.4 kHz. hookframe lesson: card_y over the "proof" (Mom below) scored card 0.52 WARN; moving the card into the empty escalator band (860) -> 0.20 OK.

### heard-as lint + escalator close-up fingers (2026-12-29 21:29 UTC)
- hearcheck heard the narrator's "riding / ride / rides" as "writing / write / writes" (Kokoro devoices the final d after the long i). run.py now prints a LINT for any line with a word in HEARD_AS (ride/rides/riding); add new pairs whenever hearcheck FAILs on a word. Fix = reword ("coming down", "I go up").
- noir `_es_close`: fingers are tapered phalanges (_pw_taper, dark outline + grey fill) with knuckle bumps, creases and pointed nails, curling more per joint; my mitten has a side thumb + ribbed cuff + seam (read as a hat before).

## skilift scene + skilift amb (2026-12-29 22:29 run, Reel 104 Chair Count)
`skilift` = side view of a night chairlift: haul rope diagonal (`_sl_cy(x)`), three chairs at SL_X (Dad ahead upper right, me, the back chair lower left, scale 1.18 so the copy reads in frame 1). One source: the night-ski floodlight on its pole, upper left, with a beam cone. Towers slide back along the rope on SL_T = 4 s (pass MY chair at t = 1.0 + 4k, global t so the sound lines up), number plates = `num` for the tower nearest my chair. Params: warm, copy, lean, cmouth, turn, wave, count, stare, meturn, lights, num; view="close" = the copy's grey face in Dad's goggles + fingers over the bar. Sound amb `skilift`: gusty wind < 1.6 kHz, rope hum 90/180/270 Hz, sheave rattle (6 knocks 0.09 s apart, 250-1800 Hz) + CC0 creak on the tower clock; pre-check clipping 0, rattles -29 dB RMS (not QUIET), no hiss block.

## postpack: one first-comment pattern + later title wins + trimmed-title check (2026-12-29 22:29 run)
(1) SCORE_FC: a trailing note after the quoted first comment ("(ig-human 81.8 PASS)") no longer hides it (printed MISSING + a false BRANCH MISMATCH). (2) A YouTube title re-written later for the same branch wins over an older one that sat closer to the first comment (High Five picked the old 76-char title). (3) When hook + " #shorts" can't fit 70 chars, a trimmed title passes the TITLE != RENDERED HOOK check if 85%+ of its words are the hook's. High Five now POSTPACK OK. Also hookvariety: "ahead" ("on the chair ahead", "up ahead") counts as a dont-away place.

### Length lint names body lines (2026-12-29 23:29)
run.py's ">33 s" LINT no longer points at the hook (shot 0 is sized by hookscore and is never the trim target). It now prints how many words to cut (~2.9 words/s over the 33 s line) and the two longest BODY lines (hook + vote line excluded) with their estimated seconds, e.g. Chair Count: "cut ~14 words; longest body lines = shot 2 (11 words, ~3.8 s), shot 4 (9 words, ~3.1 s)".

## holdsupdate.py: holds.csv from the Windsor pull (2026-12-30 00:29 run)
- `python3 -I engine/holdsupdate.py <ig_pull.json> [--dry]` (pull media_caption, timestamp, media_views, media_reel_avg_watch_time with _save_result_to_file). Matches each post to slug/part by the caption's first line vs captions/*.txt, updates rows in place only when views went up (stale caches never roll back), appends new posts, skips posts younger than 3 h, prints UNMATCHED/AMBIGUOUS captions. Replaces hand-editing holds.csv; hookvariety/holdfit read the fresh file.

## holdsupdate PART2 CHECK (2026-12-30 01:29 run)
`python3 -I engine/holdsupdate.py <pull.json>` now also prints `PART2 CHECK: median of last 10 = N v, 2x bar = M v -> ...`:
every post at/over 2x the median (DUE, or "2x, Part 2 done" when captions/ already has its next part) and any post younger
than 3 h whose views projected to 3 h clear the bar (ON PACE), so a fast opener gets its Part 2 queued a run early.
Account-level rows (followers_count, no caption) are skipped instead of printing a blank UNMATCHED.

## queuesync yt-limit line (2026-12-30 02:29 run)
`python3 -I engine/queuesync.py --due` now also prints `yt-limit: N row(s) held by the YouTube daily limit -> wait (reset ... UTC, X h)` or `RETRY NOW`,
read from youtube_queue.md rows marked `queued: YouTube daily limit hit YYYY-MM-DD HH:MM UTC` (HELD/SHELVED rows ignored). Windsor's limit resets at
midnight Pacific = 08:00 UTC, so runs before that skip the upload call instead of burning a request on a known error.

## icepool `hole` + `grip` + `wface` + `tug` (2026-12-30 03:29 run, Marco Part 5)
icepool "down" view gains: `hole` 0..1 (the ice broken open: jagged black-water hole from the crack, broken slabs tilted on its rim with
a wet white edge, slow ripple rings, a sconce glint, cold steam), `wface` 0..1 (Dad's face rising just under the black water, drawn only
inside an open hole), `grip` 0..1 (a wet grey arm reaches out of the hole's near rim, 0-60 % reach, then long fingers curl over my right
toes, knuckles catch the sconce, drips run down the arm), `tug` 0..1 (my right foot jerks as both pull). Lesson from stills r1/r2: the
grabbing hand first ended at the ankle (y 1500+) where my own arm is drawn on top, so it read as a grey pole; the hand now lands on the
toes (y ~1330), above my arm. hookvariety: "in the water" / "under the ice" count as dont-away places.

## sledtow scene + atvtow amb (2026-12-30 04:29 run, Reel 105 Thumbs Up)
`sledtow`: POV from an inner tube towed behind an ATV across a snowy farm field at night. Params speed, mydown (my mitten turns thumb-down), thumb (grey hand rises, thumb up), long, raywave (warm memory), warm, view wide|close|ray. Fence posts and snow ridges stream on a perspective curve (u^2.4) so the speed reads; the `ray` view rims helmet, shoulders and both gloves (r1 was a dark blob: whenever a beat says "his hands", the hands need their own rim light). Amb `atvtow`: single-cylinder four-stroke at 22-28 Hz firing with 2nd-8th harmonics (phones hear 45-220 Hz), tire chatter, tube hiss, ridge thumps; low-passed 2.2 kHz. Note: a `snowmobile` amb/scene already exists (Hold Tight #89); check `grep 'kind == "<name>"' engine/sound.py` before naming a new amb.

## postlog queued rows carry the YouTube title (2026-12-30 05:29 run)
When postlog.py writes a row without a YouTube id (daily limit hit, or upload later), it now appends
`(title "...")` from the latest `YouTube title: "... #shorts"` line in projects/<slug>/score.md, so the
after-08:00 upload run has the title in the queue row. Prints POSTLOG NOTE if the score has none.

## skilift `swap` + `dadback` (2026-12-30 06:29 run, Chair Count Part 2)
skilift roles are now per chair: `swap` > 0.5 puts the copy in DAD'S chair ahead (scale 1.08, turned round, Dad's pole in a grey fist,
`cwave` 0..1 waves it) and leaves the back chair riding empty (chair + bar only); `dadback` 0..1 draws the REAL Dad in the back chair
inside a shadow pool (away from the floodlight; mouth from `count`/`dwhisper`). Swap is a hard switch, so put it on a flash shot
(the floodlight "blinks" and the white flash hides the cut). Part 1 renders are unchanged (defaults swap 0, dadback 0).

## holdsupdate HOLD STANDOUT (2026-12-30 07:29 run)
`holdsupdate.py` now prints after PART2 CHECK: `HOLD STANDOUT: median watch N s, bar M s -> <post> W s (Rx)`. Any of the last 10 posts (1 h+ old) whose average watch is >= 1.25x the median watch is the shape to spin off next, even before it clears the 2x views bar (watch time leads distribution). Use it to choose between prepped Part 1s.

## ytmark.py (2026-12-30 08:29 run)
`python3 engine/ytmark.py <NN-name-partK>=<yt_id> [...] [--when HH:MM] [--dry]` marks queued youtube_queue.md rows (e.g. held by the daily upload limit) as `uploaded: <id> (...)` and appends the `| YouTube | UPLOAD |` log lines. Refuses when the row is missing, already uploaded, or the id is already logged. Use it for every upload of a row postlog.py queued earlier, instead of hand-editing.

## level_wav + dupcheck + resurfacer (2026-12-30 09:29 run)
- `film2.level_wav(wav)`: every render (and AUDIO_ONLY re-mix) now measures the final mix and, if it is outside -15 +-0.7 LUFS, applies a two-pass linear loudnorm to -15 LUFS / -1 dBTP before the sound report and mux (Thumbs Up came out -16.9 and needed a manual fix). `LEVEL=0` skips it. It prints `level_wav: X -> Y LUFS (linear|dynamic)`.
- `engine/dupcheck.py`: noir.py is one module, so a new scene reusing a helper or cache name (`_rk_static`, `_TB_CACHE`...) silently replaced the older scene's one. 9 duplicated defs + 6 duplicated caches were found; 5 old scenes crashed outright (rocker, tuckbed, cousinrow, stairtop, sledpath) and others shared caches. The earlier copies were renamed `_v1`/`_V1` within their own sections (and the dict-literal registration of the old `pond`); now all 104 scenes render a wide + close frame without error. `python3 engine/dupcheck.py` must print `clean`; run.py STOPs a render when noir.py has a duplicate. New scenes: pick an unused 2-letter prefix (`grep -n "^def _xx_" engine/noir.py`).
- New scene `resurfacer` (Reel 106 Goodnight Ice: POV on the back step of Dad's ice resurfacer in an indoor rink after close; params lights, hands, slide, long, dadturn, warm, view wide/close/dad; amber rotating beacon = the one source once the rows click off) + amb `arena` (SCENE_AMB resurfacer -> arena). The older outdoor-pond `rink` scene is untouched.

## holdsupdate TOP3/BOTTOM3 (2026-12-30 10:29 run)
holdsupdate.py now prints TOP3 / BOTTOM3 lines from the same pull (posts aged >= 3 h, score = avg watch x sqrt(views): hold leads,
reach breaks ties), so the leaderboard "top 3 vs bottom 3" line in log.md is never hand-sorted again.

## holdsupdate skips zero-view rows (2026-12-30 11:29 run)
A stale cached caption pull returned Marco P5 with 0 views / 0.0 s at 3 h, and holdsupdate added a 0/0.0 row (it can never be rolled forward wrongly, but it skewed the median and TOP/BOTTOM lists). Rows with media_views 0 are now skipped with "SKIP zero-view"; the row is added by the next pull that has real numbers.

## redlight scene + hookvariety "next lane" (2026-12-30 12:29 run, Reel 107 Rock Paper)
`redlight`: POV from the back seat looking out MY window at Dad's maroon pickup stopped in the next lane at a red light on a snowy night;
suitcases under a blue tarp in the bed. ONE source: the hanging red signal (incandescent shimmer; `go` turns it green). Params warm,
dadturn, dadfist (rock out his window), mine (my red mitten flat on the glass = paper), hand (grey hand slides out of the tarp hem and
rises in front of the tarp: grey on blue reads at phone size), scis (V opens), long, breathe (tarp rises/falls), view wide|close|dad.
`close`/`dad` views are crops of the wide frame (1.6-1.7x, cubic + unsharp) instead of a second drawing: one layout to keep right, and
the hand/Dad stay exactly where the wide shot put them (no continuity jumps). Lesson from stills r1: a round pale palm with two dark
"curled finger" ovals or crease arcs reads as a FACE (bunny / smile); a squared bony palm with folded fingers drawn as tendon lines does not.
SCENE_AMB redlight -> tollidle. hookvariety: "in the next lane" / "in the next car" count as dont-away places (the parent is in another vehicle).

## redlight Dad profile face (2026-12-30 13:29 run, Reel 107 Rock Paper)
Shot 5's profile read as a bird (long orange triangle beak on a round head). `_rpx_dad` profile now: short soft nose with a rounded tip, set brow (staring at the light), beard pushed to the face side, flat mouth, slow blink every 3.7 s. Stills r3 saved in projects/107-rock-paper-part1/. Rule: every profile head gets a nose under ~20 % of the head width, a brow and a mouth, never a single triangle.

## 2026-12-30 14:29 run.py soft-word lint
When the length LINT fires (est > LEN_MAX, 33 s), run.py now also prints "soft words to trim first" (still/just/really/actually/so/very/right/even/all/only/suddenly/"tonight,") with their shot numbers, so a trim starts with words that carry no story before touching plot lines. Body lines only (hook and vote line excluded).

## icehall scene + hotelhall amb + icedrop sfx (2026-12-30 15:29 run, Marco Part 6)
`icehall`: POV on Dad's shoulder looking back down a hotel hall. The ice machine sits FRONTAL in an end-wall alcove (IH_MAC) because a
side-wall alcove is a 40 px strip at phone size: anything the hook must show belongs on a surface facing the camera. The copy's face is
drawn then masked left of the machine edge (PIL fill (0,0,0,0) on the RGBA layer) so it reads as peeking from BEHIND. Params: warm,
lights, walk, drop, fingers, long, peek, mouth, dadturn, view wide/close/dad. Amb `hotelhall` and sfx `icedrop` use the Kenney CC0 packs.

## dumplings scene + simmer amb (2026-12-30 16:29 run, Reel 108 Coin Dumpling)
`dumplings`: POV from my chair at Grandma's kitchen table: floured board with two rows of finished dumplings, filling bowl, my plate,
my red sleeves + wrapper FG; Grandma's BACK at the old white stove stirring a pot BG (steam, snow in the window). ONE source after the
ceiling light dies: the bulb under the stove hood. Params warm, lights (1 -> 0 buzz-flickers), stir, hands (two long grey hands slide in
from the empty chair on my right), fold (0..1 = 1..7 pleats), coin, long, slide (to my plate), mine, view wide|close|gma (crops, like
redlight). Lessons from stills r0-r2: (1) hands that hold an object must be BIG (s 1.6+) with 4 plain curled fingers and ONE knuckle each;
many knuckle dots read as robot/gear claws; (2) a far arm must route around (above) the held object, never across it; (3) a crescent
dumpling = half-ellipse chord + flat ellipse belly, no rectangle base (read as a loaf); (4) light-coloured surfaces (flour board) need a
darker base colour when a warm memory grade is added, or they blow out; (5) ring outlines on clothing read as logos/symbols (infinity).
Amb `simmer` (sound.py): fridge hum harmonics, simmer bed 150-600 Hz wobbled 4-7 Hz, bubble pops, wooden-spoon scrape on the 2.6 s stir
cycle, clock tick, lowpass 3 kHz (report: bed -23 dBFS RMS, phone -28..-30 dB, no energy above ~5 kHz). SCENE_AMB dumplings -> simmer.
cv2 note: GaussianBlur takes an anisotropic sigma as sigmaX=/sigmaY= keywords, not a (sx, sy) tuple.

## holdsupdate tie-break (2026-12-30 17:29 run)
- When two captions share the same first line (vote ask), holdsupdate.py now compares the caption body (first 200 normalised chars, then a 100-char slice) against captions/*.txt and picks the single match, instead of skipping the post as AMBIGUOUS. Goodnight Ice was being dropped because Thirteen Lamps used the same "LET GO or HOLD ON" line.

## _taper_limb: long creature arms as tapered limbs (2026-12-30 18:29 run)
- noir.py `_taper_limb(d, [(x0,y0),(x1,y1),(x2,y2)], w0, w1, fill, shade, side=±1)`: a quadratic-Bezier limb drawn as ONE outline polygon, width eased w0 -> w1 (thick at the body, thin at the wrist) + a wrist-bone bump at 86 %, a darker underside band (inner 35 %, side picks which edge) and a round wrist cap. Replaces `d.line(..., width=30, joint="curve")` pipes, which read as flat grey tubes at phone size.
- Lesson: don't stamp ellipses along a path for limbs; at 1080 px it reads as a beaded rope. Offset curves -> polygon is smooth and just as cheap.
- First used by the `dumplings` grey hands (far arm now ends ON its palm instead of overshooting past it). Reuse it for any long reaching arm (icehall, redlight, shoulders...).

## Grey hands r4: tapered fingers, not sticks (2026-12-30 19:29 run)
- `_taper_limb(..., bump=6)`: pass bump=0 for fingers. In `_dm_grey`, each hand = a back-of-hand polygon (shade band on the underside) + 4 short tapered fingers (17 -> 9 px) that hook over the dumpling's ridge, plus a tapered thumb under the belly. Lesson: stroked lines + dot knuckles read as bones/robot claws once a close crop scales them up; filled tapered outlines read as flesh. Keep fingers short enough that the object they hold (and the coin) stays visible.

## voice: sentence-initial imperatives (2026-12-30 20:29 run)
"Present it now." / "Record the knock." / "Project the light." at the start of a sentence were read as the noun (PREZ-ent, REK-ord). `_hetero` now picks the verb for object/record/present/content/desert/project/subject/refuse/permit when nothing comes before and an object (the/it/them/me...) follows. "Present day", "Record player", "The project" stay nouns.

## dumplings light death: no strobe (2026-12-30 20:29 run)
The ceiling-light "buzz off" in `dumplings` was a 14 Hz square wave (0.6/1.0) = check_animation FLASHES on 12 frames in a row (f340-351), a photosensitivity risk. Now short 22% dips under 3 per second (`1 - 0.22*(sin(17t) > 0.55)`); re-render FLASHES none. Rule for every scene: light deaths flicker under 3 Hz and under ~25% brightness swing.

## shovel scene + clink / scrape sfx (2026-12-30 21:29 run, Reel 109 Clink)
New noir scene `shovel` (top of our driveway on a snow night; Dad shoveling at the street end by the mailbox under a sodium
streetlight; my blue plastic shovel FG; an old black metal shovel held by two long grey `_taper_limb` hands slides in from the right
and clinks mine with anticipation / hit / damped-overshoot settle; params warm, lights, grey, clink, long, scrape, dadturn, view
wide|close|dad). The name `driveway` was taken by the old Two Honks scene, hence `shovel`. New sound.py sfx: `clink` (CC0 Kenney
impactBell_heavy pitched +5 st, trimmed 0.45 s, band 700-6,000 Hz, plastic knock under it) and `scrape` (gritty band noise
300-2,400 Hz with a 30 Hz grain per 0.7 s push + a CC0 snow footstep, every 1.1 s for the shot). Lesson from stills r1: a pure-white
oval of snow in a shovel blade reads as an egg / cloud at phone size; use a greyer lumpy heap.

## shovel grey hands r3 + snow mound r4 (2026-12-30 22:29 run)
- `_sv_grey`: the hands now WRAP the handle. Fingers are built in the handle's own frame (unit vector along it + its normal), packed 15 px apart, 20 -> 12 px tapered, curling over the top and round under it, single fill (no shade band on fingers) on a solid back-of-hand + thumb. Greys darkened to 104/90/70. Lesson: on a bright snow background, light-grey fingers with gaps + shade stripes read as a white skeleton claw; packed darker fingers read as a hand holding something.
- `_sv_mine` snow: one low smooth mound polygon (37 points, small slow wobble) + a thin lit rim line + packed edge on the blade lip. Stacked ellipses read as a cartoon cloud; 12 sharp points read as a mountain range.

## shovel close view frames the grey hands (2026-12-30 23:29 run)
- The `shovel` view "close" used to centre between my blade and its blade (+150 px), so the grey hands sat at the right edge, small, on the shot whose line is "Long grey fingers, beside me". Now it centres on the grey hands (SV_GREY + (130, -135), zoom 1.75): hands big mid-right, my blue blade still peeking in at the left edge for "beside me".
- Lesson for every new scene: the "close" view's centre must be the impossible thing itself, not the midpoint of the two subjects. Check the render-sheet frame of the shot whose line names the monster: if the monster isn't the biggest thing in it, re-centre.
- Hook and end (loop) shot cams in Clink moved to x 0.64 so the hands sit nearer the middle in frame 1.

## sparklers scene + sparkler / lighter sfx + nyeyard amb (2026-12-31 00:29 run, Reel 110 Sparkler)
New noir scene `sparklers` (back yard before midnight, Mom on the back steps with a dead lighter, grey hand writing with a sparkler).
Reusable piece: `_sp_trail(img, txt, box, p, t)` = LIGHT-PAINTING text: digits from `_DIG` (unit-box strokes, Catmull-Rom resampled,
pen lifts between characters) drawn up to progress p as a blurred glow line + hot core, returns the tip so a hand/sparkler can follow
it. `_sp_sparks` = a burning head with spark rays re-seeded 24/s. Use it for anything written in light (flashlight, glow stick,
frost finger-writing with a different colour). Lesson from r1: join characters with pen lifts or the trail draws a connecting stroke.
sound.py: sfx `sparkler` (band-limited crackle, no broadband hiss), `lighter` (3 flint flicks on noir's 0.8 s clock), amb `nyeyard`
(low wind + far fireworks thumps on the scene's 3.3 s sky-flash clock); SCENE_AMB maps sparklers -> nyeyard.

### 2026-12-31 01:29: cyclic light beats must fade, not pop
- A light that flicks on a clock (lighter, strobe, blinker) must drive colours through a smooth 0..1 amount, never a threshold (`x if flick > 0.3 else y`): a threshold turns every cycle into a hard pop that reads as a strobe at phone size.
- `STILL_TL=0.83 python3 engine/stills.py <slug> <dir>` samples the shot's local clock at that time, so a still can catch a beat that only lives mid-cycle.

## puzzle scene + table_tap / piece_snap sfx (2026-12-31 03:29 run, Reel 111 Last Piece)
New noir scene `puzzle` (Grandpa's den at night: card table, green-shaded lamp at the table's left end = the one source, Grandpa at the
far window on the kitchen wall phone with a curly cord, back to me). Reusable trick: any printed picture on a surface (a puzzle, a
photo, a map, a board game) is drawn FLAT with PIL (`_pz_pic`) and placed with cv2.getPerspectiveTransform + warpPerspective into a
quad, alpha holes included; the same matrix maps flat points (e.g. the hole) to screen coordinates. Params warm, lights, grey, tap
(2 fingertip dips at 0.30 / 0.62 s on the shot clock), long, offer, view wide|close|gpa. sound.py: sfx `table_tap` (CC0 wood light
+3 st, same 0.30 / 0.62 s clock) and `piece_snap`. Lessons from r1: jigsaw tab circles drawn on every seam read as a grid of symbols
at phone size (keep seams faint, no tabs); a missing piece needs a dark pit + lit far rim to read as a hole; a back-view figure needs
round shoulders, a neck and a collar or it reads as a box with a ball on it; a top card (card_y 250) over the busy adult's head hides
the "adult is busy" proof, put the card over a plain area (cardigan) instead.

## grapes scene + midnight_chime / grape_drop sfx (2026-12-31 06:29 run, Reel 112 Grapes)
New noir scene `grapes` (dining room on New Year's Eve, POV from my chair: plate with a ring of 12 grapes, Dad at the TV with his back
to me counting with a raised finger on a 1.1 s clock). Reusable trick: a SCREEN as the one motivated light, whose light colour follows
what's on it (`_gq_tv` returns (rgb, strength) from a smooth burst envelope; the room glow, rim lights and dust all take that colour).
Params warm, lights, grey, long, drop, dropt (drop on the shot clock: lands 0.40 s, bounce 0.55 s), offer, view wide|close|dad.
sound.py: `midnight_chime` (bong on the same 1.1 s clock, TV-speaker band) and `grape_drop` (0.40 / 0.55 s). Lesson: run.py refuses
to render when a new scene reuses a helper name (`_gr_static` already existed): give every new scene a fresh 2-3 letter prefix.

## selfies scene (2026-12-31 09:29 run, Reel 113 Selfies)
- `selfies`: phone in my hands (reuses videocall's cached phone/hands layers) showing a camera roll of the monthly Mom-and-me flash
  selfie. Views: phone (m = month 0..11, fractional m = eased swipe: hold 30%, slide, settle), grid (3x4 "2026 photo dump" with the
  figure's eyeshine re-drawn at thumbnail size so it reads), room (Mom asleep on the couch, phone glow is the only light).
  Params new (13th photo), touch (real grey fingers onto my thumb), shutter (capture flash pop at 0.12 s). Photos are cached per month
  (lru_cache 16). The figure path through the year is SF_KEYS (window -> door -> room), clipped to the glass / door / couch back.
- voice.py EXTRA: selfie, selfies, photobomb(ed).

## selfies hdr=0: no UI text behind the hook card (2026-12-31 11:29 run)
The camera-roll header ("2026 photo dump / 12 selected") sat under the hook card on the selfies hook shot; its glyphs showed through the gaps between the card's words in frame 1. `_sf_screen` now takes `hdr` (default 1); the hook shot passes hdr=0. Rule for any scene with on-screen UI text: check frame 1 at full size for text peeking around the card, and hide that UI on the hook shot.

## suitcase scene + suitcaselap amb (2026-12-31 12:29 run, Reel 114 Suitcase)
New noir scene `suitcase` (POV pushing my red spinner suitcase down a shoveled sidewalk toward a streetlit corner; Dad waits there,
waving). Reusable tricks: (1) MOTION FROM THE GROUND: sidewalk joints placed by depth (y = vp + k / z, phase scrolled by run) flow toward
the camera, so a "we are moving" shot needs no camera move; the amb's joint clack uses the same clock (1 / (1.6 * run) s). (2) Per-shot
amb: a moving shot sets amb="suitcaselap" in the story, the stopped shots fall back to SCENE_AMB["suitcase"] = "nyeyard", so the wheels
go quiet the moment the story stops. Params warm, run, heavy, knock, zip, grey, reach, long, wave, view wide|close|dad.
Lessons from r1: a hand that is only fingertips at a seam is unreadable in frame 1 (make the impossible thing a solid back-of-hand +
4 long fingers, ~100 px wide at 1x); a long reach arm needs width 50 -> 36 or it reads as a pole with a claw; light greys (112+) glow
bone-white after the grade, stay near 98.

## Shadows vs light layers (2026-12-31 13:29)
- add_layer() is ADDITIVE light: a dark colour drawn with it changes nothing. Draw cast shadows with shapes(img, fn, alpha=..., blur=...) BEFORE the limb that casts them. Suitcase r3 grey arm = two _taper_limb segments + elbow knob + soft shadow on the lid.

## porchpots scene + potbang sfx (2026-12-31 15:29 run, Reel 115 Pot Bang)
Rhythm-ritual scenes: put the beat on ONE module constant (PP_BEAT, PP_CYC) and use the same offsets in the sfx loop, so every hit in
picture and sound lands together (sfx start = shot start + 0.02 s; picture uses the shot-local _tl). Kenney metalClick files hold
several clicks: trim strikers to ~60 ms and filter twice, or the spectrogram shows 8-10 kHz spikes between hits.

## porchpots r2: the spoon was never on screen + knit mittens (2026-12-31 16:29 run)
Pot Bang stills r1/r1b had no visible spoon: `_pp_pan` rotated it by a NEGATIVE angle, which pointed it below the wrist and out of
frame between beats, so "I banged alone" showed a pan and two blobs. Fixed: the spoon rests raised up-left, winds up, and snaps down so
its bowl lands on the rim on every hit (checked at STILL_TL=1.0 rest and 0.15 hit). New shared helper `_mitten(d, cx, cy, w, h, ang,
col)` (body + thumb + seam + ribbed cuff, rotatable) replaces rounded-rectangle mitten blobs; use it in new scenes. Rule: when a
shot's line names an action ("I banged", "I threw"), check the still at TWO clock phases (STILL_TL rest + hit) and confirm the object
doing the action is actually in frame.

## bucketsill scene + bucket_throw / bucket_set sfx (2026-12-31 18:29 run, Reel 116 Bucket)
- New noir scene `bucketsill`: POV at an open upper-floor window at night, sill FG, street + palms + far blocks + fireworks BG. Params:
  view "wide" | "bucket" (close on the pail) | "room" (Abuela asleep in her armchair, the window + pail behind her), throw 0..1 (my red
  sleeves lift, tip and empty the pail; water sheet arcs out), empty, bucket (0 = nothing on the sill), grey 0..1 (pail rises from
  behind the outer sill edge held by a long grey arm, then slides onto the sill), long, warm, eyes (grey crown + eyeshine behind the sill).
  Reusable for any window / ledge / balcony story.
- Occlusion trick without layers: anything coming up from OUTSIDE is drawn BEFORE the sill shapes, so the sill hides its lower part;
  once it lands it is drawn AFTER the sill.
- New sfx `bucket_throw` (slosh + cloth + 1.1 s pour moving away, no splash) and `bucket_set` (pail set down full + drips).
- Helper prefixes must be unique across noir.py (run.py dupcheck STOPs otherwise): grep `def _xx_` before picking one.

## dishes r3: Grandma is a person, not a pictogram (2027-01-01 13:29 run)
`_dw_gma` r3: A-line quilted coat (half-width interpolated by height: sloped shoulders, cinched waist tie with a hanging end, flared
hem that sways), curved quilting channels, scarf wrap + tail, tapered arms with elbows via _taper_limb, mittens with thumbs, knit hat
with a folded brim + ribs + pom, grey curls (bright white curls read as earmuffs), a nose toward her beam, and the free hand rising to
her mouth on a slow cycle (calling the cat) instead of hanging. Rule: a trusted person seen at distance still gets human ACTING
(one gesture that matches the narration), not just a standing shape.

## firstfoot r3: a knock on the peak beat must be SEEN (2027-01-02 00:29 run)
- `firstfoot` knock=1 now draws a 14 px jolt, a soft impact ripple + dent on the lower panel, a rattling knob with a glint and firework-lit
  dust puffs from the jamb/gap on each FF_KNOCK frame. The flash shot frames the whole hall (Dad + cellar door + coal). Rule: an off-screen
  knock on the scare shot gets at least 3 visible effects at phone size; keep a dent soft (alpha <= 0.3, blur 12) or it reads as a bullet hole.

## 2027-01-02 pushcheck
Before every commit on a run that posted, uploaded or queued anything: `git add -A workshop && python3 workshop/engine/pushcheck.py "<message>"` (from the repo root). It stops the commit when the message says posted/uploaded/queued but log.md / youtube_queue.md are not staged (the 02:29 Jan 2 run lost its log lines this way).

## 2027-01-02 busstop scene (Reel 125 Porch Light)
`busstop` = pre-dawn curb at the end of a driveway (new look: navy sky with a teal horizon band, sodium streetlight key). Params: mom (Mom at the kitchen window, both hands on a red mug, sips), porch (lantern on), blink (Mom's switch blinks the lantern twice at PL_F 0.30/0.62 s), arm (birch-white arm out of the dark porch end), cup (its palm closes over the lantern ON PL_F), face (pale tilted face in the porch dark), above (white fingers over the streetlight head), sflick (streetlight blinks twice), view wide|window|porch|road|street. Sounds: `switch2` (muffled wall-switch pair ON PL_F), `lampflick2` (CC0 glass tap pitched down + filament-buzz dropout ON PL_F); amb `busstop`. Rules learned: (1) helper prefixes must be unique in noir.py (my first `_bs_` collided with an older scene; run.py's dupcheck STOPs the render, so pick a fresh 2-3 letter prefix before writing); (2) in a zoomed proof view ("both hands on her mug") the proof must sit in the top 45 % of the crop, because the word captions sit at ~60 % and cover anything lower; (3) a held mug must stay below the chin or the face reads as a red blob at phone size.

## 2027-01-02 ovenlight scene (Reel 128 Oven Knock)
- New noir scene `ovenlight`: a dark kitchen lit from INSIDE the oven (orange key, low right) + the TV's blue flicker on Mom asleep on
  the couch through the doorway (proof-of-elsewhere). Params mom, eyes (0..1 open), shh (0..1 finger to lips), hand (0..1 grey hand
  slides up the inside of the glass), knock (1 = knocks ON OV_K 0.30 / 0.62 s: pull-back then press, fingers spread, glass flares),
  ajar (0..1 oven door open a crack, grey fingertips over its top edge), timer text; views wide|oven|couch|timer (crops).
- sfx `ovenknock2` (CC0 impactGlass_heavy -6 st + steel door-box 190/520 Hz + rack rattle, ON OV_K); amb `ovenkitchen` (room bed,
  convection fan hum, element ticks, fridge swell, TV murmur; LP 3 kHz); SCENE_AMB now maps ovenlight + shoehall.
- Rules learned in stills: a hand pressed on glass needs a SQUARED palm (an ellipse + a rim ring reads as a ball); a hand seen
  through a bright window should be a DARK silhouette with no outline ring; a finger over a face must be darker + outlined or it
  vanishes into the skin; appliance enamel next to a bright key must be dim (it blows out white and kills the night look).

## 2027-01-02 snowman scene (Reel 129 Snowman)
`snowman` (noir.py, prefix _snm_/SNM_: `snowyard`, `_sm_*` and `SM_*` already belong to older scenes; dupcheck.py STOPs a render on
a re-used name, run it after adding a scene): front yard in fresh snow, warm window key + porch lamp, Dad in the window via
`_bp_dad(mug=True)` (new kwarg: a red cocoa mug at his chest instead of the phone; default False keeps hoops unchanged), snowman of
three balls with offset-ellipse shadows CLIPPED to the balls (a chord shadow leaves a hard vertical seam), grey arm pushing out of
the middle ball (torn hole + falling chunks), index finger laid on the carrot tapping ON SNM_T, params grow (eased ~1.45x about the
base) and turn (carrot foreshortens to a cone at the camera). Views wide|nose|window|hand. sfx `carrot_tap2`, amb `frontsnow`.
Rules: a hand that TAPS something reads only when it comes DOWN onto it from above (from below it reads as a thumbs-up); near-white
subjects blow out under bloom: keep big white masses <= ~0.7 value and the key spill low.

## 2027-01-02 gasstop scene (Reel 130 Pump Four)
`gasstop` (noir.py, prefix _gz_/GZ_): POV from the back seat facing my side window at a gas station at night (new look: white-green
fluorescent canopy key with one flickering tube, warm store window as the secondary, pump 4 with a lit price display, snow flurries).
Dad at the store counter via `_bp_dad(mug=True)` (clipped to the store window). Params: dad, face (a pale upside-down face lowers from
the roof on a neck, long thin hair hanging from the brow), fingers (grey fingers curl over the glass top from the roof), tap (headliner
dents + cabin jolt + dome dip + fabric dust ON GZ_T 0.30/0.62 s), sink (the car settles ~70 px: the outside rises, the roof bows in),
fog (breath fog on the glass), view wide|store|roof|face. sfx `rooftap2` (CC0 impactPlank -4 st + roof-skin modes 235/590/1310 Hz +
CC0 cloth sift), amb `gasstation` (cabin air, ballast hum band 100-500 Hz, highway swells, pump ticks; LP 3 kHz).
Rules learned in stills: an upside-down face needs a NECK running up to whatever it hangs from, or it reads as a floating egg; brow
arcs drawn under upside-down eyes read as smiling closed eyes (leave them out); keep a pale face over a DARK background, never over
the parent's lit window (the hair hid Dad in the hook at r2); a close crop of an empty headliner is a dead picture: show the thing
the line names (fingers over the glass) with the proof (Dad at the counter) in the same frame.

## 2027-01-02 slot.py
- Log time stamps may be approximate ("17:3x UTC", "~17:33 UTC"); slot.py reads both and counts an "x" digit as 9 so the 170-min
  gap is never under-counted. Date locks read Nov-Feb month names with year rollover ("HOLD for Jan 5", "HELD for Dec 20-21").
  A Pending line item followed by "only if" within ~90 chars is CONDITIONAL: no slot, not in the undated cap. Still write exact
  minutes on REEL/STORY lines when you have them.
