"""Native language tests only execute original, reviewed synthetic programs."""
from collections import Counter
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import corpus, dataset_forge as forge, dataset_native, pilot
from tools.a7_code_learning.languages import diagnostic, PROFILES
from tools.a7_code_learning.validation import command
from tools.a7_execution_environment.workspace import canonical, digest
from .test_dataset_forge import APPROVAL, REV


class LocalFixture:
    def check(self, language, sources, *, test=None):
        name, source = next(iter(sources.items()))
        with TemporaryDirectory(prefix="a7-native-test-") as folder:
            Path(folder,name).write_text(source + ("\n"+test if test else ""), encoding="utf8")
            argv = command(language, [name], behavior=test is not None)
            # Unique outputs for concurrent test processes. Docker production
            # uses a separate private /tmp per check, so no rewrite is needed.
            argv = [arg.replace("/tmp/a7_", folder+"/a7_") for arg in argv]
            if language == "swift":
                swift = shutil.which("swiftc")
                if not swift:
                    raise RuntimeError("swiftc missing")
                if test is None:
                    argv[0] = swift
                else:
                    argv[2] = argv[2].replace("/usr/bin/swiftc", shlex.quote(swift))
            result = subprocess.run(argv, cwd=folder, capture_output=True, timeout=60)
        output = result.stdout + result.stderr
        return dict(passed=result.returncode == 0, exit_code=result.returncode,
                    reason="completed", removed=True, image="local-test-only",
                    diagnostic=diagnostic(language, output.decode(errors="replace")),
                    output_sha256=digest(output), output=output.decode(errors="replace")[:500])


HAS_ASM = (platform.system() == "Linux" and platform.machine() == "x86_64"
           and shutil.which("as") and shutil.which("ld"))
HAS_SWIFT = platform.system() == "Linux" and shutil.which("swiftc")


class NativeTests(unittest.TestCase):
    def test_capacity(self):
        for lang in dataset_native.TEMPLATES:
            rows = list(forge.programs(560,lang))
            self.assertEqual(len(rows),3360)
            self.assertEqual(len({src for p in rows for src in (p.clean,p.syntax,p.logic)}),10080)
            self.assertEqual(Counter(p.split for p in rows),dict(train=1120,validation=1120,test=1120))
            self.assertEqual(rows,list(forge.programs(560,lang)))
            self.assertTrue(all(p.test not in p.clean for p in rows))
            self.assertTrue(all(("syscall" not in p.clean if lang=="assembly" else
                                 "import Glibc" not in p.clean) for p in rows))
            for bad in (0,False,100001):
                with self.assertRaises(ValueError):
                    list(dataset_native.programs(bad,lang))

    def test_profiles_and_commands(self):
        for lang,ext in (("swift","swift"),("assembly","s")):
            self.assertEqual(PROFILES[lang][0],ext)
            self.assertIn(lang,forge.PROFILES_FORGE)
            for behavior in (False,True):
                argv=command(lang,["sample."+ext],behavior=behavior)
                self.assertEqual(argv[-1],"./sample."+ext)
                for files in (["../sample."+ext],["sample.py"],["a."+ext,"b."+ext]):
                    with self.assertRaises(ValueError):
                        command(lang,files,behavior=behavior)
            with self.assertRaises(ValueError):
                command(lang,["sample."+ext],project=True)
            db=corpus.Corpus(":memory:")
            try:
                db.ingest(pilot.fixtures([lang]),pilot.LICENSES)
                self.assertEqual([db.manifest()[s]["count"] for s in corpus.SPLITS],[2,2,2])
            finally:
                db.db.close()
        self.assertIn("-typecheck",command("swift",["sample.swift"]))
        self.assertIn("--64",command("assembly",["sample.s"]))
        self.assertIn("elf_x86_64",command("assembly",["sample.s"],behavior=True)[2])

    def test_reject_unobserved_logic(self):
        class Failure:
            def check(self,*args,**kwargs):
                return dict(passed=False,exit_code=1,reason="completed",removed=True)
        for lang in dataset_native.TEMPLATES:
            p=next(forge.programs(1,lang))
            with self.assertRaisesRegex(ValueError,"oracle"):
                forge._check(Failure(),p,p.logic,behavior=True,passed=False)

    def verify(self,lang):
        fixture=LocalFixture()
        for p in forge.programs(560,lang):
            if p.index not in (0,279,559):
                continue
            with self.subTest(family=p.family,index=p.index):
                checks=[(p.clean,None),(p.clean,p.test),(p.syntax,None),(p.logic,None),(p.logic,p.test)]
                reports=[fixture.check(lang,{"sample."+PROFILES[lang][0]:src},test=test)
                         for src,test in checks]
                self.assertEqual([r["passed"] for r in reports],[True,True,False,True,False],reports)
                self.assertEqual(reports[2]["diagnostic"],forge.SYNTAX[lang])
                self.assertEqual(reports[4]["exit_code"],42,reports)

    def verify_export(self,lang):
        with TemporaryDirectory() as folder:
            out=Path(folder)/"batch"
            manifest=forge.export(out,LocalFixture(),1,REV,APPROVAL,profile=lang)["manifest"]
            self.assertEqual([manifest["splits"][s]["count"] for s in corpus.SPLITS],[6,6,6])
            self.assertFalse(manifest["training_started"] or manifest["promoted"])
            rows=[corpus.decode(x) for x in (out/"samples.jsonl").read_bytes().splitlines()]
            proofs=[corpus.decode(x) for x in (out/"evidence.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(rows),len(proofs))
            self.assertEqual(len(rows),18)
            for row,proof in zip(rows,proofs):
                self.assertEqual(row["validation"]["evidence"],digest(canonical(proof)))
                self.assertEqual(row["inputs"],["source"])
                self.assertNotIn(proof["test"],corpus.inputs(row)[0][1])
            self.assertEqual(manifest["samples_sha256"],digest((out/"samples.jsonl").read_bytes()))

    @unittest.skipUnless(HAS_ASM,"Linux x86-64 GNU as/ld required; Assembly not homologated")
    def test_assembly_real(self):
        self.verify("assembly")
        self.verify_export("assembly")

    @unittest.skipUnless(HAS_SWIFT,"Linux swiftc required; Swift not homologated")
    def test_swift_real(self):
        self.verify("swift")
        self.verify_export("swift")
