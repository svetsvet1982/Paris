# -*- coding: utf-8 -*-
"""Validate episode sources: turns 130-150, scenes 8-12, expr>=12, no consecutive same speaker, no solo scene."""
import re, glob, sys
bad = 0; n = 0
for f in sorted(glob.glob('src/s*e*.src')):
    scenes, cur, ex, mode = [], None, 0, None
    for ln in open(f, encoding='utf-8').read().split('\n'):
        if ln.startswith('@expressions'): mode = 'x'; continue
        if mode == 'x':
            if ln.strip(): ex += 1
            continue
        if ln.startswith('## '): cur = []; scenes.append(cur); continue
        if not ln.strip() or ln.startswith(('@', '> ')): continue
        if cur is not None and ': ' in ln: cur.append(ln.split(': ', 1)[0])
    turns = sum(len(s) for s in scenes); issues = []
    if not 130 <= turns <= 150: issues.append(f'turns={turns}')
    if not 8 <= len(scenes) <= 12: issues.append(f'scenes={len(scenes)}')
    if ex < 12: issues.append(f'expr={ex}')
    run = sum(1 for s in scenes for a, b in zip(s, s[1:]) if a == b)
    if run: issues.append(f'same-speaker-consecutive={run}')
    solo = sum(1 for s in scenes if len(set(s)) < 2)
    if solo: issues.append(f'solo-scenes={solo}')
    n += 1
    if issues: bad += 1; print(f, ', '.join(issues))
print(f'{n} files, {bad} with issues')
