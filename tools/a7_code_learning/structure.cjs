// Parse untrusted bytes without project resolution, plugins or disk imports.
const ts = require("typescript");
const text = require("fs").readFileSync(0, "utf8");
const file = ts.createSourceFile("sample.ts", text, ts.ScriptTarget.ES2022, true);
const options = { noLib: true, noResolve: true, strict: true, types: [] };
const host = {
  getSourceFile: name => name === file.fileName ? file : undefined,
  fileExists: name => name === file.fileName,
  readFile: name => name === file.fileName ? text : undefined,
  writeFile() { throw Error("read only"); },
  getDefaultLibFileName: () => "", getCurrentDirectory: () => "",
  getCanonicalFileName: name => name, useCaseSensitiveFileNames: () => true,
  getNewLine: () => "\n"
};
const checker = ts.createProgram([file.fileName], options, host).getTypeChecker();
const features = [];
function visit(node) {
  features.push("ast:" + ts.SyntaxKind[node.kind]);
  if (ts.isIdentifier(node)) features.push("flags:" + checker.getTypeAtLocation(node).flags);
  ts.forEachChild(node, visit);
}
visit(file);
process.stdout.write(JSON.stringify(features));
