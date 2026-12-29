# How to make Daily Ranks videos better (research, 2026-12-11)

The user asked: "research how to make your videos better, everything you can think of." Below: what the research says, how our
Reels compare, what is already fixed in the engine, and what is still to do. Sources at the bottom. Many numbers come from creator
blogs, not platform data; treat them as directions, not laws.

## 1. Retention (the number that decides reach)
- Shorts that reach beyond subscribers usually hold ~70-80%+ average view duration; under ~60% reach stalls. A flat curve beats a
  high start that crashes. 30-50% of viewers decide in the first 0-3 s, another 15-25% leave at 3-10 s if nothing pays off.
- A visual change every 1.5-2.5 s holds best (under 1.2 s reads as noise, over 2.5 s retention dips).
  OURS: average shot 3.9-4.7 s on every Reel so far. -> FIXED: film2 AUTO-CUT splits long shots into ~2.2 s beats with a detail framing.
- Length: narrative Shorts 35-55 s; holding 80% past 45 s is hard; Instagram suggests under ~30 s for new audiences.
  OURS: 45-57 s, our best hold (Secret Knock, 19.5 s avg) was a tighter story. -> RULE: aim 35-45 s narration (~95-115 words).
- Remove dead time at the start (a 0.3 s trim can turn a cliff into a plateau); hook text and captions on screen by second 1.
  OURS: hook card at 0 s (good).
- Loops: match the last frame to frame 1 so rewatches start seamlessly (replays count on Instagram).
  OURS: a 4.5 s static vote card ends every Reel = dead air at the end. -> RULE: end=3.0; final shot = same location as the hook shot.

## 2. Platform signals
- Instagram (Mosseri, per marketing roundups): watch time + replays, sends per reach (DM shares weigh more than likes for non-followers),
  likes per reach, comment conversation, originality. Watermarks from other apps and reposts are filtered from recommendations.
  The first ~90 minutes after posting are the test window. -> Our comment replies matter; captions can invite a send
  ("send this to the friend who'd open the door") once per post, no bait.
- Instagram's "polished AI aesthetic" pushback: hand-made-looking, textured visuals do better than glossy AI renders. Our code-drawn
  noir style with grain is on the right side of this. Meta's AI label rules target photorealistic AI imagery; our narration IS an AI
  voice (YouTube description already says so).
- YouTube (July 2026 "inauthentic content" update): channels with too much repetitive, template-made content with little variation
  between videos can't be monetized. Fast posting of one template is the main risk. -> every Reel must differ in location, monster,
  twist and look; build a new scene per story (we do) and vary structure (POV, choose-your-path, stages, Part 2s).
- Cadence: Shorts advice is 3-5 per week minimum, and per-video retention tends to drop above ~7 per week. We post ~24 per day on
  Instagram. This is the biggest strategic question for the user (fewer, better videos), see "Decisions".

## 3. Story writing (horror Shorts)
- Hook mid-action or with the impossibility; one concrete contradiction (our hookscore rule holds: 75+).
- Build: calm start, small odd details, a tension spike, drop ALL audio ~0.5 s before the scare, then the hit.
- Endings: a twist, an open "what if", or a callback to the hook (callbacks make loops). Series: end on a cliffhanger, post parts close
  together, pin "start here".
- Narration: slow, deliberate, deep, with real pauses. Kokoro: "..." gives a 0.5-1 s trailing pause, a paragraph break a longer one;
  short "Every. Single. Time." sentences punch; ALL CAPS and [tags] do nothing; speed ~0.9 suits storytelling (we use 0.93).

## 4. Sound (we cannot hear, so we measure)
- Horror mixes live on contrast: normal soundscape -> remove sounds one by one -> near-silence (keep room tone, never digital zero) ->
  hit. Keep tension well below peak so the stinger has headroom; light compression only.
- A jump-scare hit is ~5 layers: pre-hit reverse swell (stops ON the hit) + sharp transient + low boom + high screech + tail.
- Ambience under narration around 15-20% of the voice level.
- Phones cannot reproduce much below ~150-250 Hz: sub drones and booms vanish on phone speakers unless they carry harmonics.
- Creepy textures: pitch down 5-12 semitones, slow 50%, reverse, big reverb, stutter slices.
- Real recorded CC0 sounds beat synthesis for footsteps, doors, cloth, breathing. CC0 libraries exist (OpenGameArt CC0 packs,
  github.com/lavenderdotpet/CC0-Public-Domain-Sounds); they need the user's OK (outside this session's repo scope, shell network blocked).
-> FIXED this session: effects bus (filters + room reverb + voice presence dip), hiss-free room tone, band-limited radio voice,
  5-layer sting (reverse swell + screech added), boom/sting/drone harmonics for phone speakers, automatic HUSH (room drops to ~12% for
  0.55 s before every flash/scare shot), sound.report() with a PHONE-INAUDIBLE check and a spectrogram to look at.

## 5. Captions and text
- 60-80% start with sound off: burned-in captions from frame 1, 1-3 words per page, bold, dark outline, inside the safe zone
  (Instagram UI covers ~110-270 px top, ~320-670 px bottom, ~120-230 px right on 1080x1920).
  OURS: Montserrat 900 at 92 px, 3-word pages, CAP_Y 1180, right 230 px kept clear (good). -> FIXED: words ran together
  ("DADCLIMBS") because the 9 px strokes ate the space; spacing widened.

## 6. Look (animation-director cues, still valid)
- One motivated light, texture, depth layers, eased motion, something alive in the air, sound on action frames.
- Frame 1 must show the impossibility clearly at phone size: the subject has to be big and readable, not a small silhouette.
  OURS: the thing on the skylight is readable but small in wide shots. -> RULE: hook shot cam zoom >= 1.3 on the subject.

## Applied this session (engine)
film2.py AUTO-CUT beats, caption spacing, hush events; sound.py effects bus, room reverb, phone harmonics, 5-layer sting, hush,
report() with phone check + spectrogram; voice.py radio hiss band-limited; AUDIO_ONLY remix; engine/stills.py.

## Still to do (next runs)
1. Shorter scripts: 35-45 s narration; end card 3.0 s; last shot returns to the hook location (loop).
2. Use "..." before the reveal line in every script; one-word sentences on the peak beat.
3. Per-scene ambience beds (wind on the roof, fridge hum in the kitchen) instead of one bedroom tone for everything.
4. Cache heavy per-frame work (roof frost) so renders take <10 min.
5. A/B the hook card (6 words vs 3 words) and length (35 s vs 50 s) and log which holds better.
6. If the user approves: real CC0 recorded foley (footsteps, door, cloth, breathing) mixed with the synthesis.

## Decisions for the user
- Posting cadence: hourly (24/day) vs fewer, better Reels (research says per-video performance and YouTube monetization both suffer
  when one template is posted very often).
- Whether to allow downloading CC0 (public-domain) sound effect packs for real foley.

## Sources
- https://aibrify.com/blog/youtube-shorts-retention-curve-playbook
- https://www.gofaceless.ai/en/blog/youtube-shorts-retention-rate-benchmarks
- https://www.dataslayer.ai/blog/instagram-algorithm-2025-complete-guide-for-marketers
- https://buffer.com/resources/instagram-algorithms/
- https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/
- https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/
- https://ghostshorts.com/blog/how-to-make-scary-story-videos-for-tiktok-2026
- https://clippie.ai/blog/dark-cartoon-ai-scary-story-tiktok
- https://pixflow.net/blog/horror-sound-design/
- https://deapi.ai/blog/kokoro-tts-guide-how-to-control-41-voices-with-nothing-but-punctuation
- https://blitzcutai.com/blog/best-caption-size-instagram-reels-2026
- https://opengameart.org/content/cc0-sounds-library , https://relatedrepos.com/gh/lavenderdotpet/CC0-Public-Domain-Sounds

## Added 2026-12-11 16:35 UTC (shortsfast format guide, checked Dec 6 2026)
- Repetition with one break: keep the same framing/layout for 3+ beats so a single change carries the scare (Monthly Photo already does this; use it in the Christmas loop idea). Give each discovery its own beat, never two in one shot. Make the changed detail big (enlarge numerals/objects) if a phone test would miss it. Source: https://shortsfast.com/blog/original-horror-stories-youtube-channels-best-examples-by-format/

## 2026-12-23 add: YouTube "inauthentic content" (July 16 2026) and our template risk
- Not monetized in YPP: generic/repetitive/template uploads with little variation; content built to be distressing to chase views; AI personas on health/finance/legal. Enforced at channel level from recent uploads. YouTube's stated test: a real narrative arc and visible creative variation, not the AI label.
- For us: keep every Reel a distinct story (new location, monster, twist, look - already the rule) AND rotate the hook formula and story structure; don't run the same "Only X... X's asleep" hook more than 2 in a row (hookvariety.py already flags 3rd-in-a-row; treat 2 as the soft cap). Source: https://hackernoon.com/youtubes-ai-slop-crackdown-cant-tell-a-directed-ai-film-from-a-bot-farm

## 2026-12-29 13:29: holdfit read (n=75 own Reels)
Sequels hold longer than fresh Part 1s (rho +0.31). Longer setup and a later flash go with fewer views (rho -0.30 / -0.34). Voice-mimic twists slightly weaker. Only-knows hooks hold best; dont-away pulls views but holds least.
