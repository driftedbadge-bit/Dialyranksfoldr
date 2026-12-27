# 88 Dryer Six, Part 1 (score, written 2026-12-27 12:29 UTC run; for the 20:29 slot, render after Still On? P9 posts at 14:29)

Fresh Part 1 in the top-3 shape (parent VISIBLE, in motion, never notices). Mom's private ritual: every Sunday night at the 24-hour
laundromat I pick the dryer and we knock twice on its round glass, for luck. Tonight dryer six knocks back, twice, from inside, while
Mom keeps folding, eyes down. The drum stops on its own... and a grey hand presses flat on the glass, wearing MY striped pajamas from
our only load. NEW location (laundromat, new scene `laundromat`), NEW monster (the thing in the dryer wearing my clothes), NEW proof
(a palm on the round window of a stopped drum). Not a text-message twist.

Hook (hookscore dont-other 94.8 STRONG; alts dont-other 84.4 "Don't knock back. Mom's right here, but the dryer is knocking.",
only-knows 62.6 "Only Mom knocks for luck. Tonight the dryer knocked back.", other 50.6 "Mom's folding. Dryer six knocked back."):
"Don't knock back. Mom's folding, but dryer six is knocking."  Card: DRYER SIX IS KNOCKING. (card_y 1300 over the table; hookframe
r2 card 0.04 / below 0.81 / loop 0.130 OK). Vote KNOCK BACK / GRAB MOM.
Voice DRY: 9 lines, 63 words, est 35.0 s incl. end card; nothing spelled out; laundry lˈɔndɹi, dryer dɹˈIəɹ, pajamas pəʤˈɑməz checked
in voice.transcript. hearcheck: 28.3 s narration, 100% heard as written. Peak lint passed after moving "Mom kept folding" after the
reveal (r1 peak was 68%).

## Six cues
- LIGHT: ONE motivated source = the long fluorescent tube on the ceiling (cool white-green, rim on Mom's hair, reflection arcs on
  every dryer window; flickers on the reveal, flick=1). Dryer windows = warm drum-lamp practicals; six's drum lamp dies as it stops.
- TEXTURE: wall tile grout, enamel dryer fronts with control strips + coin slots + number plates, striped pajama sleeve, plastic
  basket ribs, film grain.
- DEPTH: foreground = laundry basket (left) + my knees (right) + the folding table with the pile; middle = Mom folding; background
  = the dryer wall (six bottom right, never behind Mom), tube above. Lint motes + light haze between.
- MOTION: Mom folds on LD_FOLD 2.2 s (eased lift, then hands together), clothes tumble in every running drum, six's door jolts on the
  LD_KNOCK clock (0.20 / 0.46 s of each 1.6 s), six's clothes slump when it stops (stop 0 -> 1), the hand fades + presses flatter.
- EFFECTS: lint motes, faint haze, tube flicker, flash + shake on the hand, red grade on the ask.
- SOUND (DONE 12:29): new `laundromat` bed (dryer roar LP 180 + 90-400 band, cloth-tumble thuds every 0.55-0.9 s, CC0 glass ticks
  pitched -7 st, tube hum 120/240/360 Hz, LP 3 kHz) + new sfx `dryer_knock2` (CC0 wood knuckle -3 st + 150/233 Hz steel-drum body +
  tiny CC0 glass rattle, on LD_KNOCK). 12 s test: knock -6.7 peak / -19 RMS dBFS, clipping 0, spectrogram clean (knock energy under
  ~4.5 kHz, bed under ~2.5 kHz, no hiss block).

## Shots
1. HOOK: Mom folding, dryer six with the grey hand on the glass + knocking. Card over the table. dryer_knock2.
2. "Every Sunday, Mom and I do laundry." wide.
3. "We knock twice on our dryer... for luck." Mom's hand knocks six (mknock). dryer_knock2.
4. "Then two knocks came back... from inside." close on six, door jolts. dryer_knock2.
5. "Then the drum stopped..." six slows, clothes slump, lamp dies (auto hush before the flash).
6. "and a hand pressed flat against the glass." FLASH + shake + sting, tube flicker (peak ~55%).
7. "It was wearing my pajamas." close on the sleeve.
8. "Mom kept folding... She never looked up." close on Mom.
9. "Do I knock back... or grab Mom?" = hook framing (loop), red. dryer_knock2. hold 0.4.

Caption: captions/88-dryer-six-part1.txt (detect 93.9 PASS / caption.py READY).
First comment (fccheck 81.8 PASS): "Mom's on her third shirt and still hasn't looked up. Weird part? Dryer six stopped at 12:14 and the hand hasn't moved, but the glass keeps fogging right where its mouth would be. Knock back or grab Mom? Drop one word. Part 2 goes with whatever wins."
YouTube title: "Don't knock back. Mom's folding, but dryer six is knocking #shorts"

## TODO before render (render once Still On? P9 posts at 14:29 and the backlog drops under 2)
- Next run: Mom's folding pose reads stiff (towel as a flat slab): give the towel a sag curve + a corner flip; animcheck shots 2 + 4.
- Hand at phone size reads in the hook; consider longer, thinner fingers (less glove-like) and a fog patch on the glass by the palm.
- Mom's knocking arm (shot 3) crosses dryer 5's window: fine, but check the knuckle lands on six's glass on the knock clock.
directed: yes (score)
