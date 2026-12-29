"""Narrator regression test: `cd workshop && python3 engine/voice_test.py` (no audio, ~5 s).
Run after ANY change to voice.py. Each case = (text, phonemes that must appear, phonemes that must NOT appear)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice

CASES = [
    ("Dad carries me. He tries. The puppies worried.", ["kˈɛɹiz", "tɹˈIz", "pˈʌpiz", "wˈɜɹid"], ["iiz", "Iiz", "iid"]),
    ("Will you read it?", ["ɹˈid ɪt"], ["ɹˈɛd"]),
    ("Did Mom read the note?", ["ɹˈid ðə"], ["ɹˈɛd"]),
    ("Mom read the note out loud last year.", ["ɹˈɛd ðə"], []),
    ("At 2:14 AM a new photo lands.", ["tˈu fˌɔɹtˈin ˌA ˈɛm", "ɐ nˈu"], ["ɐ ˈɛm"]),
    ("At 11:58 PM the bell rings.", ["pˈi ˈɛm"], []),
    ("Driveway 2026, eleven photos.", ["twˈɛnti twˈɛnti sˈɪks"], ["θˈWzᵊnd"]),
    ("It was 1999 and I was 6.", ["nˌIntˈin nˈIndi nˈIn", "sˈɪks"], ["θˈWzᵊnd"]),
    ("About 1500 people live there.", ["wˈʌn θˈWzᵊnd fˈIv hˈʌndɹəd pˈipᵊl", "lˈɪv"], []),
    ("Since the 22nd, Dr. Smith knocked.", ["twˈɛnti sˈɛkənd", "dˈɑktəɹ smˈɪθ"], ["dˈɑktəɹ."]),
    ("On the 1st of every month.", ["fˈɜɹst"], []),
    ("A man stood there. Plan A.", ["ɐ mˈæn", "plˈæn ˈA"], []),
    ("Close the door. It's close.", ["klˈOz", "klˈOs"], []),
    ("I read it last night.", ["ɹˈɛd"], []),
    ("No one lives out here. Nobody lives there.", ["lˈɪvz"], ["lˈIvz"]),
    ("Cats have nine lives. It saved their lives.", ["lˈIvz"], ["lˈɪvz"]),
    ("You'll live. Where we live.", ["lˈɪv"], ["lˈIv"]),
    ("A live camera. The feed is live.", ["lˈIv"], ["lˈɪv"]),
    ("Wind the music box. The wind howled.", ["wˈInd ðə", "ðə wˈɪnd"], []),
    ("They had a row about it. The last row of seats.", ["ɐ ɹˈW əbˈWt", "lˈæst ɹˈO"], []),
    ("The solstice is the longest night.", ["sˈɑlstɪs"], ["sˈOlstəs"]),
    ("Santa's note. Auld Lang Syne.", ["sˈæntəz", "lˈæŋ"], ["ˈɛs ˈA ˈɛn"]),
    ("She tears the paper. Her tears fell. Dad winds the clock. The winds howled.", ["ʃi tˈɛɹz", "hɜɹ tˈɪɹz", "dˈæd wˈIndz", "ðə wˈɪndz"], []),
    ("She tied a bow in her hair. Take a bow. A deep bow to the crowd.", ["ɐ bˈO ɪn", "ɐ bˈW.", "dˈip bˈW"], []),
]

fails = 0
for text, must, mustnt in CASES:
    said, ph = voice.transcript(text)
    bad = [m for m in must if m not in ph] + [f"NOT {m}" for m in mustnt if m in ph]
    if bad:
        fails += 1; print("FAIL", repr(text), "->", said, "|", ph, "| missing:", bad)
print(f"voice_test: {len(CASES) - fails}/{len(CASES)} pass" + ("" if not voice.MISSING else f", spelled out: {voice.MISSING}"))
sys.exit(1 if fails or voice.MISSING else 0)
