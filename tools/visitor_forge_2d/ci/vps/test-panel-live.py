"""Projection integration with real child processes, private temp state, no Docker/VPS."""
import importlib.util
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import time
import unittest

source=Path(__file__).with_name('a7-panel-live.py')
spec=importlib.util.spec_from_file_location('projector',source)
p=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)

class LiveProjection(unittest.TestCase):
    def test_real_child_queue_run_completion_failure_and_stable_cursor(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            folder=root/'public'
            folder.mkdir()
            sha='a'*40
            for suffix,code in [('ABC123',0),('DEF456',7)]:
                attempt=root/(sha+'.'+suffix)
                attempt.mkdir()
                started=p.now()
                p.snapshot(folder,attempt,started,'queued')
                receipt=folder/(attempt.name+'.json')
                self.assertEqual(json.loads(receipt.read_text())['status'],'queued')
                with (attempt/'test.log').open('wb') as log:
                    child=subprocess.Popen([sys.executable,'-c',
                        "import time,sys; print('A7_CI_EVENT checkout start',flush=True); print('A7_CI_EVENT checkout pass',flush=True); print('A7_CI_EVENT unit start',flush=True); print('SECRET=never-publish',flush=True); sys.stdin.read(1); print('A7_CI_EVENT unit pass' if sys.argv[1]=='0' else '1 failed in 0.70s',flush=True); sys.exit(int(sys.argv[1]))",str(code)],stdout=log,stdin=subprocess.PIPE)
                    try:
                        limit=time.monotonic()+10
                        while time.monotonic()<limit:
                            p.snapshot(folder,attempt,started,'queued')
                            active=json.loads(receipt.read_text())
                            if active['status']=='running' and active['currentStage']=='unit':
                                break
                            time.sleep(.01)
                        self.assertEqual(active['status'],'running')
                        self.assertEqual(active['currentStage'],'unit')
                        child.stdin.write(b'x'); child.stdin.close()
                        self.assertEqual(child.wait(timeout=10),code)
                    finally:
                        if child.poll() is None:
                            child.kill()
                            child.wait()
                        if child.stdin and not child.stdin.closed:
                            child.stdin.close()
                p.snapshot(folder,attempt,started,'passed' if code==0 else 'failed',code,p.now(),1)
                final=json.loads(receipt.read_text())
                self.assertEqual(final['exitCode'],code)
                self.assertEqual(final['logs'][:len(active['logs'])],active['logs'])
                self.assertNotIn('SECRET',receipt.read_text())
                self.assertGreater(final['omittedLines'],0)
            self.assertEqual(len(list(folder.glob('*.json'))),2)
    def test_partial_line_not_published_until_newline(self):
        with tempfile.TemporaryDirectory() as directory:
            log=Path(directory)/'log'
            log.write_bytes(b'A7_CI_EVENT unit start')
            self.assertEqual(p.read_events(log)[1],[])
            with log.open('ab') as stream:
                stream.write(b'\n')
            self.assertEqual(p.read_events(log)[1],['A7_CI_EVENT unit start'])

if __name__=='__main__':
    unittest.main()
