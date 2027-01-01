# 120 Claw, Part 1 (2027-01-01 08:29 run) - score

Story: every Friday Mom's hand over mine on the claw machine stick, "three, two, drop". Tonight she's at the far prize counter
counting tickets (visible in frame 1). A cold grey hand closes over mine and counts it in Mom's voice; the claw drops by itself
and comes up with a grey doll in MY red jacket. Shape: top-3 (grey thing DOES the trusted person's ritual beside you while she
is visibly elsewhere). New location (pizza-place arcade claw machine), new monster look (reflected face in the cabinet glass),
new twist (a prize doll of me).

## Six cues
- LIGHT: ONE source = the cabinet's interior tube (cool pink-white), spilling over the control panel and my hands; far warm
  prize-counter practical as the "Mom is there" proof.
- TEXTURE: grain, glass sheen streaks, plush pile, panel scuffs, sleeve creases.
- DEPTH: counter (far, blurred) / dark cabinets + out-of-focus screen glows / claw cabinet + pile / panel, stick, my hand /
  token cup at the lens.
- MOTION: claw sways on its cable and lowers/closes eased (clawy/grab), grey hand arrives with overshoot + settle, Mom's
  counting hand bobs, marquee chase lights, eye blink.
- EFFECTS: dust in the cabinet light, reflected grey face + eyeshine in the glass, chase bulbs, token glints.
- SOUND: new amb `arcade` (cabinet hum, room air, far murmur, faint attract bleeps, LP 2.6 kHz); new sfx `claw_drop` (latch
  clunk on 0.30 s + winch whine + prong click at 1.25 s); sting on the flash; cloth on the twist.

## Shots
0 hook (wide 1.3): grey hand over mine + face in the glass + Mom at the counter. Card MOM'S AT THE COUNTER.
1 ritual: Mom's warm hand slides over mine, claw drops (claw_drop).
2 counter view 2.6x: Mom counting the ticket strip.
3 flash: grey hand closes over mine (sting).
4 "Three, two, drop... in Mom's voice": claw drops + grabs (claw_drop, shake).
5 claw view 1.9x: grey doll in my red jacket rising.
6 vote, back to the hook frame (loop): TAKE THE DOLL / RUN TO MOM.

Hooks (hookscore): "Don't let go. Mom's at the counter, but her hand is on yours." 83.0 (USED, matches frame 1) /
"Don't press drop. Mom's at the counter, but she's counting down." 84.4 / "Only Mom counts down the claw. She's across the arcade." 62.6 /
"Why is the claw machine counting down in Mom's voice?" 39.2.

First comment: "Mom just looked up from the counter and waved the ticket strip at me like we won something. The grey fingers are still wrapped around mine, and the doll is swinging in the claw, facing me. Take the doll or run to Mom? Drop one word. Part 2 goes with whatever wins." (detect 73.8 PASS)
YouTube title: "Don't let go. Mom's at the counter, but her hand is on yours #shorts" (68 chars)
Caption: captions/120-claw-part1.txt (detect 72.6 PASS, caption.py READY)
Voice DRY: 7 lines / 57 words, est ~32.8 s, all words correct (tickets guessed ticket+s = correct).
directed: yes

## Stills r1
Hook frame OK (card 0.32 / below 0.71 / loop 0.094). Fixes before animating: hook/vote cam x 0.5 -> 0.44 so Mom at the counter
is fully in the 1.3 crop; my red sleeve was a flat red bar -> underside shade, ribbed cuff, fold creases.

## Render r2 (2027-01-01 08:29 run)
- r1: card at y 250 covered Mom at the counter in the hook frame; claw_drop latch peaked -2.7 dB -> card_y 820, latch 0.22 -> 0.13, thump 0.18 -> 0.11.
- r2 videos/120-claw-part1.mp4: 29.8 s, 11.0 MB. check_animation nothing broken (17 shots avg 1.75 s, tonal range 194, -15.0 LUFS peak -0.6).
  sound clipping 0, HOT only on whoosh/claw/sting/cloth hits, no QUIET/INAUDIBLE, spectrogram speech + hits, no hiss block.
