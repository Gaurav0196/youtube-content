#!/usr/bin/env bash
# The Inked Archive: one-time setup for narrated video production.
# Installs: edge-tts (Hindi voice), ffmpeg with H.264/AAC (MP4 + audio), playwright-core + Chromium (renderer),
# Noto Sans Devanagari (Hindi text), Rhubarb Lip Sync (mouth timing), rembg (cut-outs, optional).
# Usage:  bash setup.sh            (core tools)
#         bash setup.sh --extras   (also rembg for removing image backgrounds)
set -u
cd "$(dirname "$0")"
TOOLS="$PWD/tools"; mkdir -p "$TOOLS"
ok()   { printf '  \033[32mOK\033[0m   %s\n' "$1"; }
fail() { printf '  \033[31mFAIL\033[0m %s\n' "$1"; FAILED=1; }
FAILED=0

echo "== Python packages"
python3 -m pip install -q --upgrade edge-tts imageio-ffmpeg && ok "edge-tts, imageio-ffmpeg" || fail "pip install (needs PyPI access)"

echo "== ffmpeg (H.264 + AAC)"
FF="$(python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())' 2>/dev/null)"
if [ -n "$FF" ] && "$FF" -hide_banner -encoders 2>/dev/null | grep -q libx264; then ln -sf "$FF" "$TOOLS/ffmpeg"; ok "ffmpeg -> tools/ffmpeg"; else fail "ffmpeg with libx264"; fi

echo "== Node renderer"
( cd ep01-chhaya-sita/engine && npm init -y >/dev/null 2>&1; npm i -s playwright-core @fontsource/noto-sans-devanagari ) && ok "playwright-core, Devanagari font" || fail "npm install (needs npm registry access)"
if ls /inner_container/opt/playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell >/dev/null 2>&1; then ok "Chromium (preinstalled)"
else ( cd ep01-chhaya-sita/engine && npx -y playwright install chromium-headless-shell ) && ok "Chromium" || fail "Chromium download"; fi
mkdir -p ep01-chhaya-sita/engine/fonts
cp ep01-chhaya-sita/engine/node_modules/@fontsource/noto-sans-devanagari/files/noto-sans-devanagari-devanagari-{400,600,700}-normal.woff2 ep01-chhaya-sita/engine/fonts/ 2>/dev/null && ok "font files -> engine/fonts" || fail "copy font files"

echo "== Rhubarb Lip Sync"
RV=1.13.0
if curl -fsSL -o "$TOOLS/rhubarb.zip" "https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v$RV/Rhubarb-Lip-Sync-$RV-Linux.zip"; then
  python3 -c "import zipfile;zipfile.ZipFile('$TOOLS/rhubarb.zip').extractall('$TOOLS')" && rm -f "$TOOLS/rhubarb.zip"
  RB="$(find "$TOOLS" -type f -name rhubarb | head -1)"; chmod +x "$RB"; ln -sf "$RB" "$TOOLS/rhubarb"; ok "rhubarb -> tools/rhubarb"
else fail "Rhubarb download (needs github.com + objects.githubusercontent.com)"; fi

if [ "${1:-}" = "--extras" ]; then
  echo "== Extras"
  python3 -m pip install -q "rembg[cpu]" && ok "rembg (downloads its model on first use)" || fail "rembg"
fi

echo "== Smoke tests"
python3 -m edge_tts --voice hi-IN-MadhurNeural --text "नमस्ते, द इनक्ड आर्काइव में आपका स्वागत है।" --write-media "$TOOLS/voice_test.mp3" 2>/dev/null \
  && [ -s "$TOOLS/voice_test.mp3" ] && ok "Hindi voice -> tools/voice_test.mp3" || fail "edge-tts voice (needs speech.platform.bing.com)"
[ -x "$TOOLS/ffmpeg" ] && [ -s "$TOOLS/voice_test.mp3" ] && "$TOOLS/ffmpeg" -v error -y -f lavfi -i color=c=black:s=320x180:d=2 -i "$TOOLS/voice_test.mp3" -shortest -c:v libx264 -c:a aac "$TOOLS/mp4_test.mp4" && ok "MP4 with audio" || fail "MP4 test"
[ -x "$TOOLS/rhubarb" ] && [ -s "$TOOLS/voice_test.mp3" ] && "$TOOLS/ffmpeg" -v error -y -i "$TOOLS/voice_test.mp3" "$TOOLS/voice_test.wav" && "$TOOLS/rhubarb" -q -r phonetic -f json "$TOOLS/voice_test.wav" -o "$TOOLS/lipsync_test.json" && ok "lip-sync timing" || fail "lip-sync test"

echo; [ "$FAILED" = 0 ] && echo "All set." || echo "Some steps failed. Check the sandbox network settings (Common dependencies + allow-list)."
