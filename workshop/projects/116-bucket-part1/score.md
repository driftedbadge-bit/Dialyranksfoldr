# 116 Bucket, Part 1 (score, 2026-12-31 18:29 UTC run)

Story: every NYE I sleep over at Abuela's; at midnight we throw a bucket of water out her second-floor window to throw out the old
year's bad luck, on her count of three. Tonight she fell asleep in her armchair. I throw it alone... no splash. Then the pail comes
back up over the sill, FULL, held by a long grey arm that climbed the outside wall; a grey crown with eyeshine peeks over the sill
edge. Vote THROW IT / WAKE ABUELA. Shape: private family ritual + trusted adult visible but ASLEEP + impossibility in frame 1.
Seasonal premise = a real tradition people do tonight (Cuban / Puerto Rican custom; trends.md 12-31 16:40; Grapes drew 16 shares).
Slot: render at the ~20:29 run after Pot Bang posts (backlog full until then) -> post ~23:29 UTC Dec 31 (1:29 PM HST / 6:29 PM ET NYE).

## Six cues
- LIGHT: ONE source = Abuela's reading lamp BEHIND me (right): warm spill on the sill, the pail's rim + water glint, the grey fingers;
  outside is cool night (far lit windows, palms) with NYE fireworks tinting the sky (not a key light).
- TEXTURE: grain, ribbed galvanised pail, sill paint, shawl stripes.
- DEPTH: FG sill + pail + my red sleeves; MG window frame + raised sash; BG street, palms, apartment blocks, fireworks; haze.
- MOTION: throw 0..1 (anticipation dip, eased lift, tip at 0.35-0.8, water sheet arcs out and falls, settle); grey 0..1 (pail rises
  from BEHIND the outer sill edge, slides onto the sill, slosh decays); drips off the grey fingers on a 0.37 s clock; Abuela's
  shawl breathes on 3.8 s; fingers lengthen (long) on the close + vote.
- EFFECTS: water sheet with a lamp glint, drips, fog, firework rings, eyeshine.
- SOUND: amb nyeyard (low wind + far fireworks); new sfx bucket_throw (slosh + cloth + 1.1 s pour falling away, NO splash) and
  bucket_set (CC0 heavy wood pitched -3 st + dull zinc ring + slosh + 3 drips); flash shot = hush -> sting. Test mix: throw -25 dB RMS,
  set -21 dB RMS, both "ok", everything under ~3 kHz (sfx-test-spectrogram.jpg); no hiss block.

## Shots (10)
0 hook 1.35x: pail full on the sill, grey hand on the rim, crown + eyeshine at the sill edge; card THE BUCKET CAME BACK FULL (card_y 250)
1 warm, pail on the sill: "Every New Year's, we throw water out her window."
2 throw (warm): "Out goes the bad luck."
3 room: Abuela asleep, pail on her window sill behind her: "Tonight she fell asleep."
4 throw: "At midnight, I threw it alone."
5 throw=1.0, push in on the tipped EMPTY pail over the dark: "No splash."
6 FLASH, grey 0..1 (rises from below the sill): "Then it came back up... full." <- peak ~60%
7 bucket close 1.3x, shake, bucket_set: "Long grey fingers on the rim."
8 room + the hand on the sill behind her: "She hasn't moved."
9 vote (loops to the hook framing), red, fingers lengthen: "Throw it again... or wake Abuela?"

Hooks (hookscore): 84.4 "Don't throw the water. Abuela's asleep, but it came back full." (USED; same 84.4 as the 13-word "...the bucket
came back full", shorter) | 78.8 "Don't throw it again..." | 75.1 "Only Abuela and I..." | 42.0 statement form.
Voice DRY: 10 lines, 57 words, est ~33 s; "Abuela" = ɑbwˈAlə (ah-BWAY-luh), correct; no LINT but the caption (now written).
Stills r1 -> r1b: throw arms were stick-thin with ball hands -> thick tapered sleeves, hands gripping the pail's sides; peeking head
was small and in FRONT of the sill on the right -> big crown BEHIND the sill on the left with brighter eyeshine; arm starts at the
outer sill edge; "No splash." was an empty sill (dead picture) -> tipped empty pail held out over the dark; pail metal darker (blew out).
hookframe OK 0.10 / 0.90 / 0.091.
Caption captions/116-bucket-part1.txt: detect 80.8 PASS / caption.py READY.
First comment: "It's 12:02 and the street is still popping, but the water in the bucket hasn't stopped moving. Abuela just sighed in her sleep and said my name. Those fingers are still on the rim, and I can see two little lights under the sill. Throw it or wake Abuela? Drop one word. Part 2 goes with whatever wins." (detect 84.1 PASS)
YouTube title: "Don't throw the water. Abuela's asleep, but it came back full #shorts" (69 chars)
Open for render: check the water sheet reads at phone size in motion; bucket_throw pour level vs voice in sound.report.
directed: yes (prep)

## r2 (19:29 UTC run)
- Water r1 = chain of blurred grey ellipses arcing RIGHT while the pail mouth tipped LEFT: read as a grey ghost, not water. New `_bu_water`: same pose maths as the throw, the stream leaves the pail's real mouth (outward normal + upward throw momentum), gravity + perspective shrink, translucent blue ribbon with rippling edges + bright core streak + lamp glint + droplets breaking off the head; path cut where it drops past the outer sill edge (it falls outside, no splash). water-r2.jpg = throw 0.50..0.95.
- Wire handle now tips WITH the pail (was always upright). stills-sheet-r2.jpg, hookframe OK 0.11 / 0.89 / 0.090.
- Still open at render: confirm the pour reads at phone size in motion (shots 2 + 4).
