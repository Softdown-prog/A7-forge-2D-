"""Independent offline oracles and isolated Git/SQLite fixtures for computing lessons."""
from bisect import bisect_left
from collections import deque, Counter
from pathlib import Path
import os
import shutil
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import campaign, corpus, curriculum as c, instruction_data, tokenizer
from tools.a7_code_learning.curriculum_computing import SKILLS, computing_turn
from tools.a7_code_learning.curriculum_computing_knowledge import LESSONS, DIALOGUES
from .test_curriculum import PENDING, APPROVED


def dotted(n):
    return ".".join(str((n>>shift)&255) for shift in (24,16,8,0))


class Oracles(unittest.TestCase):
    def test_filesystem_and_docker_concepts(self):
        from ntpath import dirname
        from posixpath import dirname
        for i in (1,9,333,1001,2001,3000):
            n,k=i+10,2+i%7
            self.assertTrue(computing_turn("linux-parent-path",i)[1].endswith(dirname(f"/home/aluno/lote-{n}/src")+"."))
            contents=b"line\n"*n+b"last"
            self.assertTrue(computing_turn("linux-newlines",i)[1].endswith(str(contents.count(b"\n"))+"."))
            self.assertTrue(computing_turn("windows-parent-path",i)[1].endswith(dirname(f"C:\\Projetos\\lote-{n}\\src")+"."))
            self.assertTrue(computing_turn("windows-space",i)[1].endswith(f"{(n-k)<<20} bytes."))
            prompt,answer=computing_turn("docker-port-map",i)
            self.assertIn(f"127.0.0.1:{20000+i}:{8000+k}/tcp",prompt)
            self.assertIn(f"Host {20000+i}/tcp, contêiner {8000+k}/tcp",answer)
            self.assertIn(f"{n<<20} bytes",computing_turn("docker-memory-units",i)[1])

    def test_ipv4_bitwise(self):
        for i in (1,2,5,255,256,333,1001,2001,3000):
            prefix=24+i%5
            addr=(10<<24)|((i//256)<<16)|((i%256)<<8)|((13*i)%256)
            mask=((1<<32)-1)^((1<<(32-prefix))-1)
            start=addr&mask
            end=start|((1<<(32-prefix))-1)
            self.assertTrue(computing_turn("ipv4-network",i)[1].endswith(dotted(start)+"."))
            self.assertTrue(computing_turn("ipv4-broadcast",i)[1].endswith(dotted(end)+"."))
            self.assertTrue(computing_turn("ipv4-netmask",i)[1].endswith(dotted(mask)+"."))
            self.assertTrue(computing_turn("ipv4-membership",i)[1].endswith("sim." if i%2 else "não."))
            self.assertTrue(computing_turn("ipv4-host-range",i)[1].endswith(
                f"{dotted(start+1)} a {dotted(end-1)}, {end-start-1} endereços."))

    def test_sql_in_memory(self):
        for i in (1,2,3,9,333,1001,2001,3000):
            n,k=i+10,2+i%7
            a,b=n+k,n-k
            db=sqlite3.connect(":memory:")
            try:
                db.execute("CREATE TABLE t(v INTEGER)")
                db.executemany("INSERT INTO t VALUES(?)",[(b,),(n,),(a,)])
                (value,)=db.execute("SELECT SUM(v) FROM t WHERE v >= ?",(n,)).fetchone()
                self.assertTrue(computing_turn("sql-filter-sum",i)[1].endswith(f"é {value}."))
                db.execute("DELETE FROM t")
                db.executemany("INSERT INTO t VALUES(?)",[(1,)]*n+[(None,)]*k)
                result=db.execute("SELECT COUNT(*), COUNT(v) FROM t").fetchone()
                self.assertTrue(computing_turn("sql-null-count",i)[1].endswith(str(result)+"."))
                db.executescript("CREATE TABLE clientes(id INTEGER); CREATE TABLE pedidos(cliente_id INTEGER);")
                db.executemany("INSERT INTO clientes VALUES(?)",[(n,),(a,)])
                db.executemany("INSERT INTO pedidos VALUES(?)",[(n,)]*k+[(a,)]*(i%4)+[(b,)]*2)
                result=db.execute("SELECT c.id FROM clientes c INNER JOIN pedidos p ON c.id=p.cliente_id").fetchall()
                self.assertTrue(computing_turn("sql-inner-join",i)[1].endswith(f"{len(result)} linhas."))
                db.execute("CREATE TABLE grupos(grupo TEXT)")
                db.executemany("INSERT INTO grupos VALUES(?)",[("A",)]*n+[("B",)]*k)
                result=db.execute("SELECT grupo, COUNT(*) FROM grupos GROUP BY grupo ORDER BY grupo").fetchall()
                self.assertTrue(computing_turn("sql-group-count",i)[1].endswith(", ".join(f"({g}, {count})" for g,count in result)+"."))
                db.execute("DELETE FROM t")
                db.execute("INSERT INTO t VALUES(?)",(n,))
                db.commit()
                db.execute("BEGIN")
                db.execute("UPDATE t SET v=?",(a,))
                db.rollback()
                (result,)=db.execute("SELECT v FROM t").fetchone()
                self.assertTrue(computing_turn("sql-rollback",i)[1].endswith(str(result)+"."))
            finally:
                db.close()

    @unittest.skipUnless(shutil.which("git"),"local git not installed")
    def test_git_real_isolated_index_and_history(self):
        # Never call remote commands or use user repositories, credentials or hooks.
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
            env.update(GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,HOME=str(root))
            def git(*args):
                return subprocess.check_output(["git","-c","user.name=Fixture","-c",
                    "user.email=fixture@example.invalid","-c","core.hooksPath="+os.devnull,*args],
                    cwd=root,env=env,text=True,stderr=subprocess.DEVNULL).strip()
            git("init","--template=")
            i=1
            n,k=i+10,2+i%7
            a,b=n+k,n-k
            path=root/"arquivo.txt"
            path.write_text(str(n)+"\n")
            git("add","arquivo.txt")
            git("commit","-m","base")
            base=git("rev-parse","HEAD")
            path.write_text(str(a)+"\n")
            git("add","arquivo.txt")
            path.write_text(str(b)+"\n")
            git("commit","-m","prepared")
            actual=git("show","HEAD:arquivo.txt")
            self.assertIn(f"índice: {actual}.",computing_turn("git-index-worktree",i)[1])
            self.assertEqual(path.read_text().strip(),str(b))
            tree=git("rev-parse",base+"^{tree}")
            refs=[]
            for count in (n,k):
                parent=base
                for j in range(count):
                    parent=git("commit-tree",tree,"-p",parent,"-m",f"side-{count}-{j}")
                refs.append(parent)
            ahead,behind=git("rev-list","--left-right","--count",refs[0]+"..."+refs[1]).split()
            self.assertIn(f"ahead {ahead} e behind {behind}",computing_turn("git-relative-history",i)[1])

    def test_algorithms(self):
        for i in (1,2,3,4,5,9,333,1001,2001,3000):
            n,k=i+10,2+i%7
            a,b=n+k,n-k
            values=[b,n,a,a+k]
            target=values[i%5] if i%5<4 else n+1
            j=bisect_left(values,target)
            idx=j if j<len(values) and values[j]==target else -1
            self.assertTrue(computing_turn("algo-binary-search",i)[1].endswith(f"{idx}."))
            keys=[n,b if i%2 else a,n,a if i%3 else b]
            order=[name for key in sorted(set(keys)) for name,v in zip("ABCD",keys) if key==v]
            self.assertTrue(computing_turn("algo-stable-sort",i)[1].endswith(", ".join(order)+"."))
            queue=deque([n,a]);queue.popleft();queue.append(b)
            value=queue.popleft()
            self.assertTrue(computing_turn("algo-queue",i)[1].endswith(f"{value}; fila restante: {list(queue)}."))
            stack=[n,a];stack.append(b)
            values=[stack.pop(),stack.pop()]
            self.assertTrue(computing_turn("algo-stack",i)[1].endswith(f"{values[0]} e {values[1]}, nessa ordem; pilha restante: {stack}."))
            neighbors=[a,b] if i%2 else [b,a]
            graph={n:neighbors,a:[a+k],b:[a+k],a+k:[]}
            seen={n};pending=deque([n]);order=[]
            while pending:
                v=pending.popleft();order.append(v)
                for child in graph[v]:
                    if child not in seen:
                        seen.add(child);pending.append(child)
            self.assertTrue(computing_turn("algo-bfs",i)[1].endswith(f"{order}."))
            count=sum(1 for _ in range(n) for _ in range(k))
            self.assertTrue(computing_turn("algo-loop-count",i)[1].endswith(f"{count}."))


class ProfileTests(unittest.TestCase):
    def test_computing_capacity_and_coverage(self):
        counts=Counter()
        prompts=set();ids=set();families={}
        for row in c.records(333,PENDING,profile="computing"):
            c.validate(row)
            counts[row["subject"],row["split"]]+=1
            self.assertNotIn(row["id"],ids);ids.add(row["id"])
            self.assertEqual(families.setdefault(row["family"],row["split"]),row["split"])
            for msg in row["messages"][::2]:
                self.assertNotIn(msg["text"],prompts);prompts.add(msg["text"])
        self.assertEqual(len(SKILLS),24)
        self.assertEqual(len(LESSONS),41)
        self.assertEqual(len(DIALOGUES),4)
        self.assertEqual(len(ids),10005)
        self.assertEqual(set(counts),{(s,t) for s in c.COMPUTING_SUBJECTS for t in corpus.SPLITS})
        # GH-specific conceptual material stays curated rather than cloned.
        self.assertEqual(sum(v for (s,_),v in counts.items() if s=="github"),7)

    def test_complete_preserves_old_full_and_review(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            old=c.export(root/"full",2,APPROVED,profile="full")
            old_rows=list(c.verified_rows(root/"full",old["sha256"]))
            new=c.export(root/"complete",2,APPROVED,profile="complete")
            rows=list(c.verified_rows(root/"complete",new["sha256"]))
            self.assertEqual(rows[:len(old_rows)],old_rows)
            self.assertEqual(len(rows),498)
            self.assertEqual(len(c.profile_subjects("complete")),24)
            pending=c.export(root/"computing",1,PENDING,profile="computing")
            with self.assertRaisesRegex(ValueError,"human review"):
                next(c.verified_rows(root/"computing",pending["sha256"]))
            doc=new["manifest"]
            doc["generator"]=c.FULL_GENERATOR
            path=root/"complete"/"manifest.json";path.unlink()
            pin=campaign.save(path,doc)
            with self.assertRaises(ValueError):
                next(c.verified_rows(root/"complete",pin))

    def test_dialogue_masks_and_tamper(self):
        row=next(r for r in c.records(1,PENDING,profile="computing") if r["family"]=="docker-dialogue-dead")
        expected=[]
        for m in row["messages"][1::2]:
            expected+=tokenizer.encode(" "+m["text"],boundaries=False)+[tokenizer.EOS]
        for context in (2,16,64):
            actual=[t for _,y,mask in instruction_data.response_windows(row,context=context)
                    for t,m in zip(y,mask) if m]
            self.assertEqual(actual,expected)
        with self.assertRaises(ValueError):
            c.validate(dict(row,generator=c.GENERATOR))
        with self.assertRaises(ValueError):
            c.validate(dict(row,split="test"))
