"""Explicitly granted multi-file behavior commands for the isolated validator."""
import re

FLAT = re.compile(r"[A-Za-z][A-Za-z0-9_]*\.(py|ts)\Z")
PY_PROJECT_RUN = "import os,runpy,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[1]))); runpy.run_path(sys.argv[1],run_name='__main__')"
TS_PROJECT_RUN = """const ts=require('/usr/local/typescript/lib/typescript.js');
const path=require('path');
const files=process.argv.slice(1);
const program=ts.createProgram(files,{strict:true,target:ts.ScriptTarget.ES2022,
 module:ts.ModuleKind.CommonJS,moduleResolution:ts.ModuleResolutionKind.Node10,
 rootDir:process.cwd(),outDir:'/tmp/a7-project',types:[],noEmitOnError:true});
const diagnostics=ts.getPreEmitDiagnostics(program);
if(diagnostics.length){for(const d of diagnostics)console.error('TS'+d.code+': '+ts.flattenDiagnosticMessageText(d.messageText,' '));process.exit(1);}
if(program.emit().emitSkipped)process.exit(1);
require(path.join('/tmp/a7-project',path.basename(files[0],'.ts')+'.js'));"""


def project_command(language, files, entry):
    """Closed flat-file project; entry must be first and explicitly selected."""
    if (language not in ('python', 'typescript') or len(files) < 2
            or len(files) != len(set(files)) or entry != files[0]
            or any(not isinstance(p, str) or not FLAT.fullmatch(p)
                   or not p.endswith('.py' if language == 'python' else '.ts') for p in files)):
        raise ValueError('invalid project behavior inputs')
    if language == 'python':
        return ['/usr/local/bin/python3', '-I', '-B', '-c', PY_PROJECT_RUN, './'+entry]
    return ['/usr/local/bin/node', '-e', TS_PROJECT_RUN, *('./'+p for p in files)]
