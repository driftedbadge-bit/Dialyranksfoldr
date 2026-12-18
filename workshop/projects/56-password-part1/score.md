# 56 Password, Part 1 (score, 2026-12-18 13:40 UTC; PREPPED = Three Squeezes spin-off due Dec 19, render when the backlog has room)

Story: Christmas-break blanket fort in the living room. Sister's ritual: she taps the blanket twice, you whisper "Password?", she says
"Cocoa." Tonight she's upstairs with the flu (baby monitor = proof, her empty sleeping bag + stuffed reindeer in frame). 1:20 tap, tap,
"Cocoa." before you ask. FLASH (~58%): a face pushes into the blanket from outside, far too long to be hers; she's still coughing on the
monitor; the fairy lights die one by one around it. Vote LET HER IN / STAY QUIET. Loops to the face in the blanket + the monitor.
Hook (dont-away, hookscore 85.6 STRONG): "Don't say the password. Your sister's upstairs, but it knows it." Card: SHE'S UPSTAIRS. IT'S TAPPING.
Alternates: "Don't answer. Your sister's upstairs, but she's tapping on your fort." 85.6 / "1:20 AM. Your sister's upstairs, but she's
tapping on your fort." 83.0 / "Only your sister knows our fort password. She's upstairs sick." 80.0. hookvariety: run of 1 OK.

## Six cues
- LIGHT: one motivated source = the fairy-light string pinned along the top of the fort (warm pools on the blanket under each bulb);
  the only cool light is the monitor's green LEDs. Lights die from the face outward on the reveal (lights param).
- TEXTURE: plaid wool blanket (pattern bends with the drape), fine wool noise, film grain from film2.
- DEPTH: your sleeping bag + pillow foreground (soft, dim), sister's bag/reindeer + monitor mid, blanket wall back; side sheets.
- MOTION: the face presses in on an eased curve and breathes; knuckle dents snap in and decay (exp) at FT_TAP; mouth opens slowly;
  fingers spread with an ease-out; bulbs twinkle on their own phases.
- EFFECTS: lint motes drifting in the bulb light; the face is RELIEF in the cloth (height field shaded from the bulbs above).
- SOUND: amb house; fort_tap (CC0 soft impact low-passed + 140 Hz cloth thup) on both tap shots; monitor_cough (speaker-band hiss + two
  coughs) on the monitor shots; hush + sting on the flash; creak on "way too long".

## Shots (11 + end card)
1 hook: face in blanket + monitor, zoom 1.3, keep box | 2 wide fort | 3 tap dents (fort_tap) | 4 monitor + reindeer (monitor_cough) |
5 tap, tap | 6 "Cocoa." (sister voice, the face starts) | 7 FLASH face pushes in | 8 close, long face, mouth opens, fingers |
9 monitor coughing (proof) | 10 lights die one by one, its shadow | 11 vote, back to hook framing (loop).

Checks so far: DRY SHOW_VOICE 11 lines / 72 words / ~38.0 s, lint clean (shot 7 reframed after camera-carry lint); phonemes read
(password, cocoa, coughing, upstairs, monitor all right); stills pass 2 (face moved down so the card no longer covers the eyes);
hookframe card 0.23 / below 0.40 / loop 0.070 OK. Caption captions/56-password-part1.txt: detect.py 83.7 PASS, caption.py READY.
First comment (draft): "The last bulb by the door just went out, and the monitor stopped coughing. LET HER IN or STAY QUIET? One word, Part 2 follows the winner."
YouTube title (draft): "Don't say the password. Your sister's upstairs, but it knows it #shorts" (69 chars).

Render 2026-12-18 19:45 UTC: check_animation clean (21 shots avg 1.81 s, no blank/flash/frozen, tonal 108 = dark noir, sheet read OK),
sound.report clean. eyescheck: "cocoa" heard "coco" (homophone, now auto-passed); "A face" heard "Her face" -> reworded to
"Then a face pushes into the blanket..." (73 words) and re-rendered with the new `fort` ambience bed.
