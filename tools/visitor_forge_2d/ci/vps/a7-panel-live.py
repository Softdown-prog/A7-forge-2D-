#!/usr/bin/env python3
"""Trusted host-only display projection. No Docker, GitHub API, or job control."""
import datetime
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time

RUN = re.compile(r'[0-9a-f]{40}\.[A-Za-z0-9]{6}')
SHA = re.compile(r'[0-9a-f]{40}')
STAGES = ('admission', 'checkout', 'selection', 'unit', 'wheel', 'browser', 'cleanup')
EVENT = re.compile(r'A7_CI_EVENT (admission|checkout|selection|unit|wheel|browser|cleanup) (start|pass)')
SUMMARY = re.compile(r'(?:(?:[0-9]{1,7} (?:passed|failed|skipped|deselected|errors?|warnings?))(?:, )?){1,8} in [0-9]{1,7}(?:\.[0-9]{1,3})?s')
MAX_LINES = 2000
MAX_RAW = 8388700

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def publish(path, value):
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, prefix='.live-', delete=False) as stream:
        temp = Path(stream.name)
        try:
            json.dump(value, stream, separators=(',', ':'))
            stream.flush()
            os.fchmod(stream.fileno(), 0o640)
            os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)

def read_events(log):
    steps = {stage:'pending' for stage in STAGES}
    lines = []
    omitted = 0
    try:
        with log.open('rb') as stream:
            raw = stream.read(MAX_RAW)
    except FileNotFoundError:
        raw = b''
    # Only complete lines, to ensure a cursor never changes meaning on reconnect.
    for line in raw.split(b'\n')[:-1]:
        value = line.decode('utf-8', 'replace').strip('\r')
        match = EVENT.fullmatch(value)
        if match:
            stage, action = match.groups()
            steps[stage] = 'running' if action == 'start' else 'passed'
        elif len(value)>160 or not SUMMARY.fullmatch(value):
            omitted += 1
            continue
        if len(lines) < MAX_LINES:
            lines.append(value)
        else:
            omitted += 1
    return steps, lines, omitted

def snapshot(folder, attempt, started, phase, code=None, finished=None, duration=None):
    if not RUN.fullmatch(attempt.name):
        raise ValueError('invalid attempt')
    steps, lines, omitted = read_events(attempt/'test.log')
    if phase == 'queued' and steps['checkout'] != 'pending':
        phase = 'running'
    if phase in ('passed','failed','cancelled','timed_out','deferred'):
        for stage in steps:
            if steps[stage] == 'running':
                steps[stage] = 'unknown'
    current = next((stage for stage in reversed(STAGES) if steps[stage]=='running'), None)
    value = dict(version=2, project='asset-forge-2d', id=attempt.name, sha=attempt.name[:40],
                 branch='main', status=phase, queuedAt=started, observedAt=now(),
                 finishedAt=finished, exitCode=code, durationSeconds=duration,
                 currentStage=current, stages=[dict(id=s,status=steps[s]) for s in STAGES],
                 logs=lines, omittedLines=omitted)
    publish(folder/(attempt.name+'.json'),value)

def main():
    action, folder_arg, *args = sys.argv[1:]
    folder = Path(folder_arg)
    if not folder.is_dir() or folder.is_symlink():
        return
    if action == 'commits':
        shas = [x for x in args if SHA.fullmatch(x)][:30]
        publish(folder/'commits.json',dict(version=2,project='asset-forge-2d',branch='main',shas=shas,observedAt=now()))
    elif action == 'prune':
        state = Path(args[0])
        for path in folder.glob('*.json'):
            if RUN.fullmatch(path.stem) and not (state/'runs'/path.stem).is_dir():
                path.unlink()
    elif action == 'watch':
        attempt, started, parent = Path(args[0]), args[1], int(args[2])
        while os.getppid() == parent:
            snapshot(folder,attempt,started,'queued')
            time.sleep(2)
    elif action == 'finish':
        attempt,started,phase,code,finished,duration=args
        snapshot(folder,Path(attempt),started,phase,int(code),finished,int(duration))
    elif action == 'queue':
        snapshot(folder,Path(args[0]),args[1],'queued')
    else:
        raise ValueError('unsupported projection operation')

if __name__ == '__main__':
    main()
