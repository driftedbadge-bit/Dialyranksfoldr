# 96 Strike Part 1 (PREMISE, 2026-12-28 14:29 run; fresh Part 1 for the 20:29 slot, after Goodnight Notes posts at 17:29)

Why: backlog after this run = 1 (Goodnight Notes #95) + Marco P2 held (Marco P1 299 v at 9 h, 2x = 437, not due). The 20:29 slot needs a fresh Part 1.
Shape: winning Secret Knock shape (a private family ritual something else knows), trusted grandparent VISIBLE beside you in frame 1, ordinary night out, binary vote.
New place: a small-town bowling alley after close (never used). New monster: something at the dark pin end that sends Grandpa's ball back up the return with its own fingers still in the holes, and talks in Grandpa's voice. Twist is NOT a text message.

## Hook (hookscore 84.4 STRONG, formula dont-other, hookvariety OK run of 1)
"Don't roll it. Grandpa's right here, but fingers are in his ball."
Alts: "Don't pick it up. Grandpa's beside you, but the ball's still warm." 85.6 (less visual: warmth can't be seen in frame 1);
"Don't touch the ball. Grandpa's bowling, but it came back warm." 84.4; "Only your grandpa bowls our lucky last frame. Something rolled back." 80.0;
"Only your grandpa blows on the ball. It came back blowing." 52.2 (rejected).
Chosen over the 85.6 alt because the impossibility (grey fingers in the red ball) is visible and readable at phone size in frame 1.
Card (<= 6 words): "THOSE AREN'T GRANDPA'S FINGERS"

## Draft narration (~60 words, target <= 31 s)
Don't roll it. Grandpa's right here, but fingers are in his ball.
Every Sunday after close, Grandpa and I bowl one last frame. He blows on his red ball for luck... and I roll it.
Tonight the lane lights were off past the foul line. I rolled. No pins fell. No crash.
Then the return rumbled... and his ball came back. With three grey fingers still in the holes.
Grandpa was right beside me, holding his shoes.
From the dark end of lane nine, in his voice... "Your turn."
Roll it back... or run?

Voice watch-list for the DRY check: "bowl" / "bowling", "foul line", "lane nine", "rumbled", "close" (heteronym: here = closing time /kloʊz/), "roll".

## Shots (frame 1 = the impossibility, big)
1. HOOK: low POV at the ball return: the red ball sits on the rack with three long grey fingers hooked in its holes; Grandpa (cardigan, white hair) stands right of frame holding his shoes. cam 1.35 on the ball + Grandpa's face.
2. Ritual (warm grade): Grandpa lifts the ball to his lips and blows on it, I take it.
3. "Tonight": lane POV down lane nine, lit to the foul line then black; the ball rolls into the dark (eased, slowing).
4. Silence: pin end stays black, no crash (hush).
5. The return rumbles, the hood flap shivers, the ball rises out (overshoot + settle).
6. FLASH: fingers close-up in the holes, they flex once. Sting.
7. Grandpa beside me, shoes in hand, eyes on the dark lane.
8. Lane end: two pale eyes low in the black, "Your turn."
9. Loop: back to the hook frame (ball + fingers + Grandpa), the lane lights flicker once. End card vote ROLL IT BACK / RUN.

## Six cues
LIGHT: one source, the lane's overhead strip above the approach (warm sodium); everything past the foul line falls to black.
TEXTURE: grain, polished-wood lane reflections (streaky highlights), carpet pattern on the floor. DEPTH: ball return (fg) / Grandpa + approach (mid) / dark pin deck (bg), faint haze from the snack-bar heater.
MOTION: eased roll that decelerates into the dark, return hood flap anticipation, fingers flex with overshoot + settle, Grandpa's head turn. EFFECTS: dust motes in the strip light, a buzzing neon "STARLITE" sign flicker on the far wall.
SOUND: empty-hall room tone (low), ball roll rumble (low-pass, no hiss), missing pin crash = hush 0.6 s, return machine rumble + clunk on the ball landing, soft sting, Grandpa-voice line band-limited and distant.

## To build (15:29-19:29 runs)
New noir scene `lanes` (approach / return / lane-end views) + sfx `ballroll` + `return_clunk` (synth or CC0), story dict STRIKE in stories.py, DRY voice check, stills, render after Goodnight Notes posts (backlog rule), for 20:29.
Caption line 1: "Comment one word: ROLL IT BACK or RUN. Part 2 follows the winner." YouTube title: "Don't roll it. Grandpa's right here, but fingers are in his ball #shorts" (check < 70 chars; trim to "Don't roll it. Grandpa's here, but fingers are in his ball #shorts" = 66).

## SCORE (2026-12-28 15:29 run) - built as story dict STRIKE (engine/stories.py), scene `lanes`, bed `alley`, sfx `ballroll` / `return_clunk`
Final narration (DRY voice check clean, 9 lines / 68 words, est 36.6 s; renders usually land ~15% under the estimate):
1 HOOK "Don't roll it. Grandpa's right here, but fingers are in his ball." card THOSE AREN'T GRANDPA'S FINGERS (approach, fingers + flex, cam 1.32)
2 "Every Sunday after closing, Grandpa blows on his ball... and I roll it." (approach, held=1 warm memory) - "after closing" avoids the close/close heteronym
3 "Tonight, lane nine was dark past the foul line." (lane view, roll 0->1 into the black; sfx ballroll)
4 "No pins. No crash." (lane view, strip flick; no sfx = the silence)
5 "Then his ball came back..." (return view, rise 0->1 + rumble; sfx return_clunk)
6 "with three grey fingers in it." FLASH (return close, fingers 0->1 + flex; sting; auto hush before)
7 "Grandpa was right beside me." (approach close on Grandpa, look 0->1)
8 "And lane nine said, in his voice... your turn." (lane view, eyes 0->1 in the black pin end, cam 1.6->1.9)
9 LOOP "Roll it back... or run?" (= hook framing, eyes 0.7, flick, red grade) + end card ROLL IT BACK / RUN
Stills r1 -> r2: ball + fingers moved/enlarged (LN_BALL 360,1135, r 130), Grandpa nudged in (655): r1 had the ball half off the left edge under the card. Hookframe OK (card 0.05, loop 0.093).
Fingers r1 read as robot claws (straight segments rising up); r2 = fingers leave the holes and hug the sphere (spider-grip), dark outline + taper + nails + sheen: reads as fingers at phone size.
Nits to fix before render: Grandpa's white hair reads a bit like a cap (add tufts); card_y could go to 1530.
First comment (draft, write final at post time): "Grandpa hasn't moved. He's still holding his shoes, staring at lane nine, and the fingers in his ball just tapped twice. Roll it back or run? One word. Part 2 goes with the winner."

## 2026-12-28 16:29 run
- Stills r3: Grandpa's hair redrawn as a balding crown (bare scalp + three thin comb-over strands + fuller side puffs over the ears) instead of the solid white chord that read as a cap; strip rim light moved to an arc on the crown. Hookframe OK (card 0.05, loop 0.093). A radial-wisp try (r3a) read as a spiky crown and was dropped.
- Caption written: captions/96-strike-part1.txt (detect 89.3 PASS, caption READY, capcheck MATCHES). Render after Goodnight Notes posts (17:29), for 20:29.
