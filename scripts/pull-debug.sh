#!/usr/bin/env bash
# Pull the app's own debug record (DebugDump.cs: log.txt, the last camera frames the sheet reader worked on) from a phone.
#   scripts/pull-debug.sh ios [device id]      -> docs/qa/debug-<time>/   (iPhone / iPad, via devicectl)
#   scripts/pull-debug.sh android [serial]     (adb; needs a debuggable build, else use adb logcat)
set -euo pipefail; cd "$(dirname "$0")/.."
PKG=today.onemorething.doodlive; OUT="docs/qa/debug-$(date +%Y%m%d-%H%M%S)"; mkdir -p "$OUT"
case "${1:-ios}" in
  ios)
    DEV="${2:-$(xcrun devicectl list devices 2>/dev/null | awk '/(iPhone|iPad)/ && $0 !~ /simulat/ && $0 !~ /unavailable/ {for(i=1;i<=NF;i++) if ($i ~ /^[0-9A-F]{8}-[0-9A-F]{16}$/) {print $i; exit}}')}"
    for f in log.txt capture-frame.jpg capture-page.jpg finder-small.jpg; do
      xcrun devicectl device copy from --device "$DEV" --domain-type appDataContainer --domain-identifier "$PKG" \
        --source "Documents/debug/$f" --destination "$OUT/$f" >/dev/null 2>&1 && echo "  $f" || echo "  (no $f)"
    done ;;
  android)
    ADB="${ADB:-$HOME/Library/Android/sdk/platform-tools/adb}"; S="${2:-$($ADB devices | awk 'NR>1 && $2=="device"{print $1}' | head -1)}"
    D="/sdcard/Android/data/$PKG/files/debug"
    for f in log.txt capture-frame.jpg capture-page.jpg finder-small.jpg; do "$ADB" -s "$S" pull "$D/$f" "$OUT/$f" >/dev/null 2>&1 && echo "  $f" || echo "  (no $f)"; done ;;
esac
echo "== $OUT"
