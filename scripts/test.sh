#!/usr/bin/env bash
# The whole offline test set: everything that can be checked without a phone, in about two minutes.
#   scripts/test.sh            all suites, a PASS / FAIL line each, exit 1 if any failed
#   scripts/test.sh fonts page only the named suites
# Suites
#   strings  every UI string exists in all nine languages (tools/i18n/strings.json)
#   fonts    every character shown is in the face that draws it (tests/check_fonts.py)
#   tokens   web/tokens.css and DesignTokens.cs are what tools/design/tokens.json generates
#   detect   corner markers + title band on 200 synthetic camera frames (tests/vision): >= 95 % read, never a wrong story
#   reader   the same frames right way up and upside down: both read, the device's way up learnt (SheetReader.cs)
#   page     the colours a scan returns against the page put in the frame; a wrong pose is reported (PageWarp.ReadPage)
#   eraser   tools/audit/linefree.py still matches PageWarp.EraseLines byte for byte
#   gait     no plain walk or run clip swings arm and leg on the same side (tools/story/fix_gait.py, report mode)
#   ios      the last Xcode export is an AR build: ARKit library, camera permission code, 120 Hz key (if unity/Builds/ios exists)
# On a phone (not run here): scripts/qa-shots.sh and scripts/qa-langs.sh (Android screenshots per screen and language),
# scripts/pull-debug.sh (the app's own record: log, frame rate, the camera frames the reader worked on).
set -uo pipefail; cd "$(dirname "$0")/.."
PY="${PY:-menv python}"; TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
ALL=(strings fonts tokens detect reader page eraser gait ios); WANT=("$@"); [ ${#WANT[@]} -eq 0 ] && WANT=("${ALL[@]}")
want() { local s; for s in "${WANT[@]}"; do [ "$s" = "$1" ] && return 0; done; return 1; }
FAILED=(); RESULTS=()
run() {   # name, command...
  local name=$1; shift; want "$name" || return 0
  local out; out="$("$@" 2>&1)"; local rc=$?
  local last; last="$(printf '%s\n' "$out" | grep -v '^PASS$\|^FAIL$' | tail -1)"
  if [ $rc -eq 0 ]; then RESULTS+=("PASS  $name  ${last:0:150}"); else RESULTS+=("FAIL  $name  ${last:0:150}"); FAILED+=("$name"); printf '%s\n' "---- $name" "$out" | tail -25; fi
}
strings() { python3 - <<'PY'
import json, sys
s = json.load(open("tools/i18n/strings.json", encoding="utf-8")); langs = set()
for k, v in s.items():
    if not k.startswith("_"): langs |= set(v)
bad = [k for k, v in s.items() if not k.startswith("_") and (set(v) != langs or any(not t for t in v.values()))]
print(f"{len(s)} keys x {len(langs)} languages, {len(bad)} incomplete {bad[:8]}"); sys.exit(1 if bad else 0)
PY
}
tokens() {
  local a b; a="$(cat web/tokens.css unity/Assets/DoodLive/Scripts/DesignTokens.cs | shasum)"
  python3 tools/gen_tokens.py >/dev/null; b="$(cat web/tokens.css unity/Assets/DoodLive/Scripts/DesignTokens.cs | shasum)"
  [ "$a" = "$b" ] && echo "generated files match tokens.json" || { echo "tokens.css / DesignTokens.cs were stale (regenerated now)"; return 1; }
}
vision_ready=0
vision() {   # mode
  if [ $vision_ready -eq 0 ]; then
    $PY tests/vision/make_synthetic.py "$TMP/frames" 200 7 colour >/dev/null || { echo "make_synthetic failed"; return 1; }
    dotnet build tests/vision -c Release 2>&1 | grep -q "Build succeeded" || { dotnet build tests/vision -c Release 2>&1 | grep " error " | head -5; return 1; }
    vision_ready=1
  fi
  tests/vision/bin/Release/net8.0/VisionTest "$TMP/frames" $1
}
gait() { local o; o="$(python3 tools/story/fix_gait.py | tail -1)"; echo "$o"; case "$o" in "0 clips fixed"*) return 0;; *) return 1;; esac; }
ios() {
  local x=unity/Builds/ios; [ -d "$x" ] || { echo "no export yet (scripts/build-ios.sh)"; return 0; }
  local bad=""
  find "$x" -name libUnityARKit.a | grep -q . || bad="$bad no-ARKit-library"
  grep -q "#define UNITY_USES_WEBCAM 1" "$x/Classes/Preprocessor.h" || bad="$bad no-camera-permission-code"
  grep -A1 CADisableMinimumFrameDurationOnPhone "$x/Info.plist" | grep -q "<true" || bad="$bad 120Hz-key-not-true"
  grep -q NSCameraUsageDescription "$x/Info.plist" || bad="$bad no-camera-usage-text"
  [ -z "$bad" ] && echo "export $(cat unity/Builds/ios.fingerprint 2>/dev/null): ARKit library, camera code, 120 Hz key, camera text" || { echo "export is missing:$bad"; return 1; }
}
vision_detect() { vision ""; }; vision_reader() { vision reader; }; vision_page() { vision page; }
run strings strings
run fonts $PY tests/check_fonts.py
run tokens tokens
# run() calls in a subshell-free way so the frames are generated once
if want detect || want reader || want page; then vision "" >/dev/null 2>&1; fi
run detect vision_detect; run reader vision_reader; run page vision_page
run eraser $PY tools/audit/eraser_check.py
run gait gait
run ios ios
echo; printf '%s\n' "${RESULTS[@]}"
[ ${#FAILED[@]} -eq 0 ] && echo "ALL PASS" || { echo "FAILED: ${FAILED[*]}"; exit 1; }
