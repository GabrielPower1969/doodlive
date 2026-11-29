#!/usr/bin/env bash
# Build the native Unity APK: unity/Builds/DoodLive.apk (ARM64, IL2CPP, ARCore required).
# Needs Unity 6.3 LTS (6000.3) + Android module (SDK/NDK/OpenJDK) on THIS machine only; phones just `adb install` the APK.
# Two batch runs on purpose: Setup changes scripting defines, so Build must start in a fresh editor (LESSONS L22).
#
# Usage: scripts/build-apk.sh [--skip-setup]     Env: UNITY=/path/to/Unity (default: Hub 6000.3.27f1)
# Windows: run from Git Bash with UNITY=E:/.../Editor/Unity.exe, ADB=.../platform-tools/adb.exe and a python3 on PATH.
set -euo pipefail
cd "$(dirname "$0")/../unity"
UNITY="${UNITY:-/Applications/Unity/Hub/Editor/6000.3.27f1/Unity.app/Contents/MacOS/Unity}"
[ -x "$UNITY" ] || { echo "Unity not found at $UNITY (set UNITY=...)"; exit 1; }
if command -v pgrep >/dev/null && pgrep -f "projectPath $PWD" >/dev/null; then echo "Another Unity has this project open; close it first"; exit 1; fi
rm -f Temp/UnityLockfile   # left behind by a crashed editor; safe when no editor is running (checked above)
mkdir -p Logs Builds
# platform layer rule (docs/PLATFORM-ARCHITECTURE.md §1.1): system-specific code lives only in Scripts/Platform/ and Editor/
leak=$(grep -rnE "UNITY_ANDROID|UNITY_IOS|AndroidJava|UnityEngine\.Android|DllImport" --include='*.cs' Assets/DoodLive | grep -v "/Platform/" | grep -v "/Editor/" || true)
[ -z "$leak" ] || { echo "Platform code outside Assets/DoodLive/Scripts/Platform:"; echo "$leak"; exit 1; }
python3 ../tools/i18n/check_keys.py || exit 1   # every L10n.T("key") exists in strings.json
run() {
  local method=$1 log="Logs/$1-$(date +%Y%m%d-%H%M%S).log"
  echo "== $method (log: unity/$log)"
  "$UNITY" -batchmode -nographics -quit -projectPath "$PWD" -buildTarget Android \
    -executeMethod "DoodLive.EditorTools.DoodLiveSetup.$method" -logFile "$PWD/$log" || {
      grep -E "error CS|Error building|BuildFailedException|DoodLive build" "$log" | head -20; exit 1; }
}
# fingerprint = git short sha (+dirty) . UTC time; baked into versionName and Resources by DoodLiveSetup.Build
FP="$(git -C .. rev-parse --short HEAD)$(git -C .. diff --quiet HEAD -- unity web assets tools ':!web/build.json' 2>/dev/null || echo -dirty).$(date -u +%Y%m%d-%H%M)"
export DOODLIVE_FINGERPRINT="$FP"
[ "${1:-}" = "--skip-setup" ] || run Setup
run Build
echo "$FP" > Builds/DoodLive.apk.fingerprint
ls -la Builds/DoodLive.apk
echo "build fingerprint: $FP   (install + verify with scripts/install-apk.sh)"
