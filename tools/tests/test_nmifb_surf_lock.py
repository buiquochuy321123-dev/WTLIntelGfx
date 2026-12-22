#!/usr/bin/env python3
# NMIntelFB maps the scan-out surface lazily from callPlatformFunction, which NVAccel can call from two threads. The check
# for "not mapped yet" and the map itself must be under one lock, or both threads map and one map leaks.
# <wtl> project: xegfx | author: watchthelight </wtl>
import os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
src = open(os.path.join(ROOT, 'kexts', 'NMIntelFB', 'intelfb.cpp'), encoding='utf-8').read()
fails = []
m = re.search(r'IOReturn NMIntelFB::callPlatformFunction.*?\n\}\n', src, re.S)
body = m.group(0) if m else ''
if 'fSurfLock' not in body or 'IOLockLock(fSurfLock)' not in body: fails.append('callPlatformFunction maps the surface without a lock')
else:
    lk, ck, ul = (body.find(x) for x in ('IOLockLock(fSurfLock)', 'if (!fSurfMap) mapSurface()', 'IOLockUnlock(fSurfLock)'))
    if not (0 <= lk < ck < ul): fails.append('the check and the map are not between lock and unlock')
if 'fSurfLock = IOLockAlloc()' not in src: fails.append('the lock is never allocated')
if 'IOLockFree(fSurfLock)' not in src: fails.append('the lock is never freed')
if fails:
    print('\n'.join('FAIL ' + f for f in fails)); sys.exit(1)
print('ok: nmifb_surf_lock')
