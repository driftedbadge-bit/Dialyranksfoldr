# 48 Santa's Note, Part 1 - score (animation-director, self-approved against review.md; unattended run 2026-12-17 15:30 UTC)

Story: every Christmas Eve Mom writes Santa's thank-you note herself, loopy handwriting, tiny reindeer at the bottom. Tonight she
fell asleep on the couch at ten. At 2:30 a pen starts scratching at the coffee table: her handwriting, while she snores. The cookie
bite has far too many teeth. Last line: "See you upstairs." FLASH: something folded up inside the fireplace, eyes open; it leans
out and reaches across the hearth. Vote WAKE MOM / RUN UPSTAIRS. Shape = top-3 (Mom's private ritual + Mom asleep IN frame).
Post Dec 23 evening UTC or Dec 24 (Christmas Eve). Hook "Don't read Santa's note. Mom's asleep, but the pen is moving."
(hookscore 92.6 STRONG; alternates 59.6 / 42.2 / 42.2; hookvariety: dont-asleep-but run of 1 OK). Card MOM'S ASLEEP. THE PEN ISN'T.

LIGHT    one warm key: the dying fire (uneven ember flicker) under the stocking mantel; the frosted window = cold counter-tone only.
TEXTURE  brick mortar, plaid blanket, cream card with italic handwriting revealed letter by letter, grain + boil.
DEPTH    foreground coffee table (cookie plate, milk, note + pen) / Mom on the couch / fireplace + mantel / window with snow.
MOTION   pen wiggles while writing (writing=1), handwriting reveal paced to the narration; Mom's shoulder breathes (5 s cycle);
         the thing: cubic-eased unfold (head drops out of the firebox, arm crosses the hearth), slow breathing, fingers flex.
EFFECTS  sparks drifting up the chimney mouth, snow past the window, ember glow pulsing, warm dust in the close-ups.
SOUND    `fire` bed (amb_map hearth -> fire), NEW `pen_scratch` foley (ballpoint strokes 1.5-4.5 kHz, letter-rate wobble, table
         thumps, separate streaks in the spectrogram), snore, cloth, sting with auto hush.

Shots (12): hook (note + pen moving, Mom asleep behind) / note close-up ritual / reindeer signature / Mom asleep at ten /
2:30 pen scratching (room) / her handwriting (close-up) / Mom still snoring / cookie bite with too many teeth / the last line... /
FLASH "See you upstairs." - the thing in the firebox opens its eyes / it reaches out / vote, loops to the hook framing.

Stills pass 1: the old firebox figure (ellipse + trapezoid + 2 stick legs) rebuilt as `_hh_thing` (continuous ember-rimmed
silhouette: knees jammed above its shoulders, head peering between them, arms around the shins, fingers hooked over the brick;
unfold leans it out). Shot 3 showed the default "Dear Santa" text -> blank card (note=0) before 2:30. Hook cam 1.3 -> 1.6 on the
note so card text, pen and Mom all read at phone size (hookframe card 0.17 / below 0.63 / loop 0.099 OK).
Next pass: the free pen is a thin line in the room view -> thicker pen + tip glint; bite close-up could show tooth marks more clearly.
Voice: DRY SHOW_VOICE 12 lines, 74 words (~38.7 s); read (present) = ɹˈid, Santa's via pron, reindeer ɹˈAndˌɪɹ, upstairs ˌʌpstˈɛɹz.

## Render 2026-12-23 04:29 run
- Render 1 (32.6 s): eyescheck 98%: "way too many teeth" heard as "weighed too many teeth" -> reworded "far too many teeth" (hearcheck 100%), re-rendered.
- Render 2 (32.3 s, 62 words, 15 shots avg 2.15 s): check_animation nothing broken, -15.4 LUFS, peak -0.8 dB, clipping 0, hush before the sting, spectrogram speech-shaped (no hiss block). eyescheck 98%: full-file whisper heard "line... See" as "is he"; the 13.5-18.5 s and 14.5-19.5 s clips transcribe "Then the last line. See you upstairs." exactly (context artefact, not the voice). "far too many teeth" confirmed. Pen now visible in the room view (rim + glint, engine change this run). Directed: yes.
