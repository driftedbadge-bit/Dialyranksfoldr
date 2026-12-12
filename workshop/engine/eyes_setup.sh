#!/bin/bash
# One-time-per-container setup for engine/eyescheck.py (each scheduled run starts in a fresh container).
# claude-eyes (MIT) + whisper.cpp (MIT) built from source + the small.en whisper model. ~3-4 min. Idempotent.
set -e
command -v eyes >/dev/null || pip install -q --break-system-packages "git+https://github.com/moritzkremb/claude-eyes@a5409613b2bfba96147efbebb6c92b400fe305c8"
if ! command -v whisper-cli >/dev/null; then
  D=$(mktemp -d); git clone -q --depth 1 https://github.com/ggml-org/whisper.cpp "$D/w"
  (cd "$D/w" && cmake -B build -DCMAKE_BUILD_TYPE=Release -DWHISPER_BUILD_TESTS=OFF >/dev/null && cmake --build build -j8 --target whisper-cli >/dev/null)
  cp -P "$D"/w/build/bin/lib*.so* /usr/local/lib/ && ldconfig 2>/dev/null; cp "$D/w/build/bin/whisper-cli" /usr/local/bin/
fi
ls ~/.cache/eyes/models/ggml-small.en.bin >/dev/null 2>&1 || eyes setup --download-model small.en >/dev/null
eyes setup | tail -1
