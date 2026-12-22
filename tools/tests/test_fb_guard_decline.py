#!/usr/bin/env python3
# The framebuffer kexts count a start in NVRAM before they bring the panel up, because a hang cannot count itself
# afterwards. A start that returns false has not hung, so it has to take its own count back: otherwise two clean declines
# within 120 s of each other switch the driver off for good (the guard only clears from a start that runs).
# <wtl> project: xegfx | author: watchthelight </wtl>
import os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def check(body, count, undo):
    """Problems in one start() body: after the count call every way out except 'return true' has to undo it."""
    m = re.search(r'\b' + count + r'\(\)', body)
    if not m: return ['%s is not called in start()' % count]
    if not re.search(r'=\s*' + count + r'\(\)', body): return ['the result of %s is not kept, so the undo cannot tell whether it counted' % count]
    fails = []
    after = body[m.end():]
    for line in after.split('\n'):
        for r in re.finditer(r'\breturn\b([^;]*);', line):
            if r.group(1).strip() == 'true': continue
            if not re.search(undo + r'\(', line) or re.search(r'return\s+\w+(::\w+)*::start\(', line):
                fails.append('a way out of start() after the count does not take it back: ' + line.strip()[:110])
    return fails

GOOD = '''bool X::start(IOService *p) {
    bool counted = fooGuardCount();
    if (!Base::start(p)) { if (counted) fooGuardUndo(); return false; }
    return true; }'''
BAD1 = GOOD.replace('if (counted) fooGuardUndo(); ', '')
BAD2 = GOOD.replace('    if (!Base::start(p)) { if (counted) fooGuardUndo(); return false; }\n    return true;', '    return Base::start(p);')
fails = []
if check(GOOD, 'fooGuardCount', 'fooGuardUndo'): fails.append('the checker flags a start() that undoes its count: ' + '; '.join(check(GOOD, 'fooGuardCount', 'fooGuardUndo')))
for n, b in (('a return false without the undo', BAD1), ('a return of the base start result', BAD2)):
    if not check(b, 'fooGuardCount', 'fooGuardUndo'): fails.append('the checker passes ' + n)

for kext, count, undo, head in (('NMIntelFB', 'nmifbGuardCount', 'nmifbGuardUndo', r'bool NMIntelFB::start\(IOService \*provider\)\n\{.*?\n\}\n'),):
    src = open(os.path.join(ROOT, 'kexts', kext, 'intelfb.cpp'), encoding='utf-8').read()
    m = re.search(head, src, re.S)
    if not m: fails.append(kext + ': start() not found'); continue
    fails += [kext + ': ' + f for f in check(m.group(0), count, undo)]
if fails:
    print('\n'.join('FAIL ' + f for f in fails)); sys.exit(1)
print('ok: fb_guard_decline')
