# source this before using workshop/animation-skills (novitckii kit) in a run:   source engine/kitenv.sh
# - sends npm through the agent proxy (registry.npmjs.org is in NO_PROXY but has no direct DNS here)
# - points HyperFrames + the kit at the pre-installed Chromium (never run "playwright install")
# - installs the kit's node packages once (three.js, fonts; Playwright is linked to the global one) and GSAP from cdnjs
KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../animation-skills/kit" && pwd)"
NP=$(echo "${NO_PROXY:-}" | sed 's/registry.npmjs.org,//')
export NO_PROXY="$NP" no_proxy="$NP" GLOBAL_AGENT_NO_PROXY="$NP"
[ -n "${HTTPS_PROXY:-}" ] && export npm_config_proxy="$HTTPS_PROXY" npm_config_https_proxy="$HTTPS_PROXY" npm_config_noproxy="$NP"
HS=$(ls /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1)
[ -n "$HS" ] && export HYPERFRAMES_BROWSER_PATH="$HS"
if [ ! -d "$KIT_DIR/node_modules/three" ]; then
  (cd "$KIT_DIR" && npm install --silent --no-audit --no-fund) || echo "kitenv: npm install failed (network settings?)"
fi
G=$(npm root -g)
for p in playwright playwright-core; do
  [ -L "$KIT_DIR/node_modules/$p" ] || { rm -rf "$KIT_DIR/node_modules/$p"; ln -s "$G/$p" "$KIT_DIR/node_modules/$p"; }
done
mkdir -p "$KIT_DIR/vendor"
[ -s "$KIT_DIR/vendor/gsap.min.js" ] || curl -fsS -o "$KIT_DIR/vendor/gsap.min.js" https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js || echo "kitenv: GSAP download failed"
export NODE_PATH="$KIT_DIR/node_modules"
echo "kitenv: ready (three.js $( [ -d "$KIT_DIR/node_modules/three" ] && echo ok || echo MISSING ), GSAP $( [ -s "$KIT_DIR/vendor/gsap.min.js" ] && echo ok || echo MISSING ), browser ${HS:-MISSING})"
