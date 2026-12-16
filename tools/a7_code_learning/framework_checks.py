"""Fixed Angular/Node sandbox contract for the Angular Forge profile."""
ANGULAR_CHECK = r"""
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {spawnSync} = require('node:child_process');
const [mode, source] = process.argv.slice(1);
if (!['compile', 'behavior'].includes(mode) || source !== './sample.ts') process.exit(1);
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'a7-ng-'));
const modules = '/opt/a7-frameworks/node_modules';
const cfg = path.join(root, 'tsconfig.json');
fs.symlinkSync(modules, path.join(root, 'node_modules'), 'dir');
fs.copyFileSync(source, path.join(root, 'sample.ts'));
fs.writeFileSync(path.join(root, 'package.json'), '{"type":"module"}');
fs.writeFileSync(cfg, JSON.stringify({
  files: ['sample.ts'],
  compilerOptions: {strict: true, skipLibCheck: true, types: [], target: 'ES2022',
    module: 'ESNext', moduleResolution: 'bundler', experimentalDecorators: true,
    noEmit: mode === 'compile', noEmitOnError: true, outDir: 'out'},
  angularCompilerOptions: {strictTemplates: true, compilationMode: 'full'}
}));
const built = spawnSync(process.execPath, [path.join(modules, '.bin/ngc'), '-p', cfg],
  {cwd: root, stdio: 'inherit', timeout: 45_000});
if (built.status !== 0 || built.error || built.signal) process.exit(1);
if (mode === 'behavior') {
  import(pathToFileURL(path.join(root, 'out/sample.js')).href).catch(error => {
    if (error instanceof Error && error.message === 'A7_ORACLE_MISMATCH') {
      console.error('A7_ORACLE_MISMATCH'); process.exitCode = 42;
    } else {
      console.error(error); process.exitCode = 1;
    }
  });
}
"""
