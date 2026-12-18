# 52 Snow Angels, Part 1 - score (2026-12-18 01:50 UTC)
Spin-off in the ODK3 shape (2x rule: ODK3 stocking 361 views = 2.3x median): Dad's holiday ritual + one too many.
Hook (dont-asleep-but, hookscore 83.0, 2 sentences): "Don't look at the yard. Dad's asleep, but there's a third snow angel."
Card: TWO SNOW ANGELS. NOW THREE.  Vote: WAKE DAD (wake icon, new) / SHUT THE BLINDS (hide). Loops to yard + Dad.

## Six cues
- LIGHT: one motivated key for the yard = the eave floodlight (cool white, cone through the falling snow, pool on the snow);
  inside only a low warm table lamp = rim on the back of Dad's head and the chair. Warm/cool split = inside safe / outside wrong.
- TEXTURE: frost blooming from the glass corners, grain + boil, chair tufting, plaid blanket, packed-snow hollows with crisp edges.
- DEPTH: Dad + recliner + cocoa (foreground, dark, rim-lit) / glass + mullion + blinds stack (mid) / angels, fence, pines (far).
- MOTION: snow falls at varying speed; Dad's head rises and falls on a 3.2 s snore; steam curls off the cocoa; the thing's arms
  sweep on a 1.4 s sine (eased, never linear), its head lifts (smoothstep) on "still sweeping".
- EFFECTS: falling snow outside only, warm dust inside, stir of powder by the glass before the flash, fog.
- SOUND: winterwin bed; snore on the hook / cocoa / vote shots; steps_snow on the ritual; tick on "third angel"; hush then sting
  on the flash; new `snow_swish` (CC0 snow crunch + band-passed brush every 0.7 s) on the stir and the sweeping arms.

## Shots (all `angelyard`)
0 HOOK third angel + Dad asleep (keep AY_KEEP) | 1 ritual wide | 2 big + little angel | 3 Dad + cocoa | 4 third angel by fence |
5 no footprints wide | 6 snow by the glass stirs (hush) | 7 FLASH fourth angel, grey thing lying in it | 8 arms still sweeping,
head lifts (red) | 9 vote, hook framing (loop).
Checks so far: DRY SHOW_VOICE 10 lines / 85 words ok (angels, footprints guessed correctly); hookframe card 0.13 / below 0.67 /
loop 0.141 OK (pass 3: third angel moved to x 610 so frame 1 holds it and Dad's head together).
