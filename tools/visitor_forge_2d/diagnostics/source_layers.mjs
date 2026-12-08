import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';

export function blobHash(text) {
  return createHash('sha1').update(`blob ${Buffer.byteLength(text)}\0`).update(text).digest('hex');
}

export function applyRules(text, rule) {
  if (blobHash(text) !== rule.sha) throw Error(`Source hash mismatch: ${rule.path}`);
  for (const { from, to } of rule.edits) {
    if (!from || text.split(from).length !== 2) throw Error(`Non-unique source anchor: ${rule.path}`);
    text = text.replace(from, () => to);
  }
  return text;
}

export async function sourceLayerPlugin(root, rules) {
  const patched = new Map();
  for (const rule of rules) {
    if (!/^src\/[\w/.-]+\.ts$/.test(rule.path) || rule.path.split('/').includes('..'))
      throw Error('Invalid source layer path');
    const file = resolve(root, rule.path);
    if (patched.has(file)) throw Error('Duplicate source layer path');
    patched.set(file, applyRules(await readFile(file, 'utf8'), rule));
  }
  const used = new Set();
  return {
    name: 'explicit-source-layer',
    setup(build) {
      build.onLoad({ filter: /\.ts$/ }, args => {
        if (!patched.has(args.path)) return;
        used.add(args.path);
        return { contents: patched.get(args.path), loader: 'ts', resolveDir: resolve(args.path, '..') };
      });
      build.onEnd(result => {
        if (!result.errors.length && used.size !== patched.size)
          return { errors: [{ text: 'Not all declared source layer files were bundled' }] };
      });
    },
  };
}
