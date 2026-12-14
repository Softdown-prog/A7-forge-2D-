"""Real local compiler/behavior checks: built-in synthetic templates only."""
from collections import Counter
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import corpus, dataset_projects as forge, project_checks
from tools.a7_code_learning.languages import diagnostic
from tools.a7_execution_environment.workspace import canonical, digest

APPROVAL = dict(reviewer='test-fixture', license='CC0-1.0', license_evidence='a7://test-only/project-fixture')


class ProjectFixture:
    def __init__(self):
        self.calls = 0

    def check(self, language, sources, *, test=None, project_entry=None):
        self.calls += 1
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name, text in sources.items():
                (root/name).write_text(text + ('\n'+test if name == project_entry else ''), encoding='utf8')
            if test is not None:
                argv = project_checks.project_command(language, list(sources), project_entry)
                argv[0] = sys.executable if language == 'python' else shutil.which('node')
                if language == 'typescript':
                    ts = Path(shutil.which('tsc')).resolve().parent.parent/'lib/typescript.js'
                    if not ts.is_file():
                        ts = Path(shutil.which('tsc')).resolve().parent/'typescript.js'
                    argv[2] = argv[2].replace('/usr/local/typescript/lib/typescript.js', str(ts)).replace('/tmp/a7-project', str(root/'out'))
            elif language == 'python':
                argv = [sys.executable, '-I', '-B', '-c',
                        "import sys;from pathlib import Path;[compile(Path(p).read_bytes(),p,'exec') for p in sys.argv[1:]]", *sources]
            else:
                argv = ['tsc', '--noEmit', '--strict', '--pretty', 'false', '--target', 'ES2022',
                        '--module', 'ESNext', '--moduleResolution', 'bundler', *sources]
            result = subprocess.run(argv, cwd=root, capture_output=True, timeout=30)
            raw = result.stdout+result.stderr
            return dict(passed=result.returncode == 0, reason='completed', removed=True,
                        diagnostic=diagnostic(language, raw.decode(errors='replace')) if result.returncode else None,
                        image='local-test-only', output_sha256=digest(raw))


class ProjectTests(unittest.TestCase):
    def test_commands_require_closed_project_entry(self):
        for language, files, entry in [('python',['main.py','helper.py'],'main.py'),
                                       ('typescript',['main.ts','helper.ts'],'main.ts')]:
            self.assertIn('./'+entry, project_checks.project_command(language, files, entry))
            for bad, selected in [(files,files[1]),([entry,entry],entry),([entry,'../bad.py'],entry),([entry],entry)]:
                with self.assertRaises(ValueError):
                    project_checks.project_command(language,bad,selected)

    def test_families_stable(self):
        projects = list(forge.projects(3))
        self.assertEqual(projects, list(forge.projects(3)))
        self.assertEqual(len(projects),18)
        self.assertEqual(len({p.family for p in projects}),6)
        for p in projects:
            self.assertEqual(len(p.clean),2)
            self.assertEqual(p.clean[1],p.broken_import[1])
            self.assertEqual(p.clean[0],p.broken_logic[0])
            self.assertNotEqual(p.clean,p.broken_import)
            self.assertNotEqual(p.clean,p.broken_logic)
        with self.assertRaises(ValueError):
            list(forge.projects(0))

    def test_project_records_and_real_compilers(self):
        db = corpus.Corpus(':memory:')
        self.addCleanup(db.db.close)
        validator = ProjectFixture()
        rows = []
        for row, proof in forge.records(validator,1,'a'*40,APPROVAL):
            db.ingest([row], {'CC0-1.0':[APPROVAL['license_evidence']]})
            self.assertEqual(row['validation']['evidence'],digest(canonical(proof)))
            self.assertEqual(len(corpus.inputs(row)),2)
            self.assertEqual(proof['sources_sha256'],digest(canonical(dict(corpus.inputs(row)))))
            self.assertNotIn(proof['test'],str(corpus.inputs(row)))
            if row['category'] != 'clean':
                patch = row['artifacts'][row['targets']['patch']]
                self.assertEqual(patch['path'],proof['repair_path'])
                self.assertNotEqual(dict(corpus.inputs(row))[patch['path']],patch['text'])
            rows.append(row)
        self.assertEqual(len(rows),18)
        self.assertEqual(Counter(r['category'] for r in rows),dict(clean=6,logic=6,**{'import':6}))
        self.assertEqual([db.manifest()[s]['count'] for s in corpus.SPLITS],[6,6,6])
        self.assertEqual(validator.calls,33)
