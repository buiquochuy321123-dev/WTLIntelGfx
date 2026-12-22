#!/bin/bash
# NMIntelFB boot guard: a boot in which WindowServer went active has to leave a zero count in NVRAM (removeProperty does
# not reach it), so that good boots never add up to the two starts that switch the driver off.
# <wtl> project: xegfx | author: watchthelight </wtl>
set -u
HERE=$(cd "$(dirname "$0")" && pwd); SRC=$HERE/../../kexts/NMIntelFB/intelfb.cpp
T=$(mktemp -d); trap 'rm -f "$T"/*; rmdir "$T"' EXIT
CXX=${CXX:-clang++}; FLAGS="-std=c++17 -fno-rtti -fno-exceptions -nostdlib++ -Wall -Wno-unused-function -Wno-nullability-completeness"
{ grep -m1 '^#define NMIFB_GUARD_VAR' "$SRC"
  python3 "$HERE/host/extract.py" "$SRC" nmifbGuardStarts nmifbGuardTripped nmifbGuardCount nmifbGuardClear; } > "$T/nmifb_guard.inc" \
  || python "$HERE/host/extract.py" "$SRC" nmifbGuardStarts nmifbGuardTripped nmifbGuardCount nmifbGuardClear > "$T/nmifb_guard.inc"
cp "$HERE"/host/*.h "$HERE"/host/nmifb_guard_test.cpp "$T/"
$CXX $FLAGS -I"$T" "$T/nmifb_guard_test.cpp" -o "$T/t" || { echo "FAIL: build"; exit 1; }
fail=0; ck() { [ "$2" = "$3" ] || { echo "FAIL: $1: got $2, want $3"; fail=1; }; }
run() { "$T/t" "$T/state" "$1" | tr '\n' ' '; }
# three good boots: WindowServer goes active every time. The driver must never trip.
rm -f "$T/state"
for n in 1 2 3; do
  out=$(run clear)
  case "$out" in *tripped=0*) ;; *) echo "FAIL: good boot $n: guard tripped ($out)"; fail=1;; esac
  case "$out" in *stored=0*) ;; *) echo "FAIL: good boot $n: count left in NVRAM ($out)"; fail=1;; esac
done
# the guard must still work: two starts that never reach WindowServer switch the driver off on the third boot
rm -f "$T/state"
out=$(run noclear); case "$out" in *tripped=0*stored=1*) ;; *) echo "FAIL: first bad boot ($out)"; fail=1;; esac
out=$(run noclear); case "$out" in *tripped=0*stored=2*) ;; *) echo "FAIL: second bad boot ($out)"; fail=1;; esac
out=$(run noclear); case "$out" in *tripped=1*) ;; *) echo "FAIL: third boot did not trip ($out)"; fail=1;; esac
# the count has to be flushed to NVRAM when it is written, before a hang can lose it
rm -f "$T/state"; out=$(run noclear)
case "$out" in *synced_after_count=1*) ;; *) echo "FAIL: count not synced ($out)"; fail=1;; esac
[ "$fail" = 0 ] && echo "ok: nmifb_guard"; exit $fail
