# 86 Hold Your Breath, Part 1 (score, written 2026-12-27 03:29 UTC run; for the first free slot after Whistle Back, ~11:31 UTC Dec 27, unless the Still On? P8 vote shows first -> P9 finale)

Fresh Part 1 in the top-3 shape (parent VISIBLE, in motion, touch from behind). Mom's private ritual: on the last bus home we both
hold our breath through the river tunnel till the orange lights end. Tonight nobody else got on. Halfway through, something behind
my head is breathing: the window by my ear fogs up in a circle. Then cold grey fingers curl over my seat onto my shoulder. Mom
opens her eyes and stares at the window, not at me.
NEW location: night bus in a tunnel, camera looking BACK at our row (new scene `nightbus`). NEW monster: the breather in the empty
seat behind. NEW proof: both of us visibly holding our breath (puffed cheeks) while the window fogs.

Hook (hookscore dont-other 87.0 STRONG; alts dont-asleep-but 85.6 "Don't breathe in the tunnel. Mom's asleep, but..." (story
doesn't fit: Mom has to be holding her breath), other 57.2; hookvariety dont-other run of 1, breaks the only-knows run of 2):
"Don't breathe in the tunnel. Something behind you still is."  Card: MOM IS HOLDING HER BREATH. (card_y 300, in the ceiling).
Vote BREATHE / KEEP HOLDING.
Voice DRY: 8 lines, 68 words, est 36.6 s incl. end card, nothing guessed or spelled out; setup lint passes (<= 18 words).
hookframe r3: card 0.34 / below 0.66 / loop 0.105 OK.

## Six cues
- LIGHT: ONE motivated source = the tunnel's sodium lamps passing the windows: an orange sweep every 0.5 s (noir.NB_LAMP) that
  crosses the window behind my head, my face, then Mom's (soft knee so faces never white out) and travels down the far windows
  with a delay. The bus's own ceiling strip is a faint cool line. Shot 2 (street, tun 0) = slower cool street light.
- TEXTURE: moquette speckle on the seat backs, knit beanie ribs, scarf ribs, window condensation droplets + drips, film grain.
- DEPTH: foreground = our seat row (me at the window, Mom on the aisle) + the grey hand; middle = the rows behind + grab poles;
  background = the bus receding to the rear window and the tunnel glow; the lamp sweep runs front-to-back through all three.
- MOTION: bus jiggle (two sines, my head bobs 1.2x Mom's), lamp sweep every 0.5 s, tunnel tiles stream in the window, cheeks puff
  in (eased), window fog swells/fades on NB_BREATH 2.2 s, fingers slide over the seat and curl (eased), Mom's eyes snap open.
- EFFECTS: dust in the orange sweeps, window fog + droplets, flash + shake on the fingers, red grade on the ask.
- SOUND (DONE 03:29): new `nightbus` bed (28 Hz diesel hum via 84-336 Hz harmonics, tunnel roar 60-450 Hz, a soft 250-800 Hz
  "whum" per passing lamp on NB_LAMP, CC0 metal rattle ticks pitched down, CC0 seat creaks; nothing above ~2.5 kHz) + new sfx
  `breath_back` (slow breathing from behind on NB_BREATH: inhale 400-1400 Hz, longer exhale 180-900 Hz with a 30 Hz wet rasp,
  LP 2.4 kHz). Test mix 12 s: breath -22 dB RMS / phone -27, bed clean, spectrogram no hiss block. Sting on the flash, auto hush.

## Shots
1. HOOK: both cheeks puffed, Mom's eyes open toward the window, fog on the window, grey fingers on my shoulder. Card in the ceiling.
2. "Mom and I take the last bus home." wide, street light (tun 0), no puff.
3. "In tunnels, we hold our breath... till the lights end." both, cheeks puff in, orange sweep starts.
4. "Tonight, nobody else got on." toward the empty rows behind (empty 1).
5. "Halfway through... I heard breathing. Slow. Right behind my head." close on me + the window; fog blooms; breath_back.
6. "Then... cold fingers curled over my seat." FLASH + shake + sting, fingers slide in (peak ~60%).
7. "Mom opened her eyes. She's staring at the window... not at me." close on Mom, eyes open looking at the window, hand in frame.
8. "Do I breathe... or keep holding?" = hook framing (loop). hold 0.4.

Caption: captions/86-hold-your-breath-part1.txt (detect 74.6 PASS / caption.py READY).
First comment (fccheck 95.1 PASS): "Mom's cheeks are still puffed and she hasn't blinked once. Weird part? We passed the light with the cracked cover at 11:52 and the circle on my window keeps fogging up, two breaths for every one of mine. Breathe or keep holding? Drop one word. Part 2 goes with whatever wins."
YouTube title: "Don't breathe in the tunnel. Something behind you still is #shorts"

## TODO before render (render once the backlog drops under 2, i.e. after Blast Off P1 posts at 05:29)
- DONE 03:29: fingers taper (3 segments, wide at the knuckle, thin at the tip) + moved onto MY shoulder (r3: they sat on Mom's coat).
- DONE 03:29: fog patch stronger + a brighter condensation edge ring; reads at phone size in stills-r4.jpg.
- DONE 03:29: knees + rounded shoulders + window-side arm shadow; Mom's eyes in shot 7 point left at the window (stills-r4.jpg).
- DONE 04:29: animate-check (engine/animcheck.py, 3 s @30 fps) shots 2,4,5,6: swing 13-14%, max frame step <0.01 = sweep, no strobe/pulse; cheeks ease in over the shot; fingers slide over the seat and curl smoothly. READY TO RENDER.
directed: yes (score)
