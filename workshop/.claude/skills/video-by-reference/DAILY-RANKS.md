# How Daily Ranks uses this skill (read before SKILL.md)

Source: https://github.com/ishuagrawal/skills (skills/video-by-reference), commit 63278582, MIT licence (LICENSE here). Installed 2026-12-12 at the user's request.

- USE Phase 1 (study the reference) on a reference Reel/Short the user sends or attaches: `python3 -I .claude/skills/video-by-reference/scripts/analyze_media.py <video> --out <dir>` measures cuts, shot lengths, palette, luminance, loudness, silences. Write the style bible to research/refs/<name>.md (hook timing, cut rhythm in the first 15 s, text style/size/position, where the scare lands, how it ends and loops).
- Copy the FORMULA only (pacing, hook pattern, text style, structure). Never the reference's script, characters, footage, voice or audio.
- RENDER with our own engine (film2 + noir.py, engine/run.py) at 1080x1920 for Reels, not this skill's JS engine, unless a new scene genuinely needs it. Keep our voice, sound and QC rules (README); its "original synthesized score" is not used: no music under the narration.
- USE `scripts/review.py <film>` next to check_animation.py as a second QC pass when useful.
- This workspace cannot download from YouTube/Instagram: the user attaches the clip or a screen recording.
- Unattended runs: no questions; the animation-director skill still applies to every video.
