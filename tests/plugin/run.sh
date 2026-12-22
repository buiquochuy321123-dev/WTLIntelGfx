#!/bin/sh
# <wtl> project: xegfx | author: watchthelight </wtl>
# Host tests for plugin/ that need no Apple headers. The Objective-C itself is not compiled here (build_plugin.sh needs
# macOS), so commit() is also checked as text.
#   sh tests/plugin/run.sh       (CC defaults to cc)
here=$(cd "$(dirname "$0")" && pwd)
root=$here/../..
out=${OUT:-${TMPDIR:-/tmp}/xe-plugin-test.$$}
mkdir -p "$out" || exit 2
rc=0
${CC:-cc} -Wall -I"$root/plugin" -o "$out/commit_wait_test" "$here/commit_wait_test.c" || exit 2
"$out/commit_wait_test" || rc=1
# -[NVMTLCommandBuffer commit]: its wait must not be waitUntilCompleted (that also waits for the completed handlers,
# which may commit again or sync to the committing thread), and must go through nvmtl_commit_waits
body=$(sed -n '/^- (void)commit {$/,/NVMTL_DEBUG_WAIT_EACH/p' "$root/plugin/NVMTLObjects.m" | grep -v '^ *//')
case "$body" in *nvmtl_commit_waits*) echo "ok   commit() asks nvmtl_commit_waits" ;; *) echo "FAIL commit() does not use nvmtl_commit_waits"; rc=1 ;; esac
case "$body" in *waitUntilCompleted*) echo "FAIL commit() waits with waitUntilCompleted before the debug path"; rc=1 ;; *) echo "ok   commit() does not wait for handlers" ;; esac
exit $rc
