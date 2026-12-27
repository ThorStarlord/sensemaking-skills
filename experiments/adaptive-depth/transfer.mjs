// Node 24. Probe actual cache invalidation with the image module narrowed to
// its native object predicate. No upload, credentials or installed packages.
import {stripTypeScriptTypes} from 'node:module';
import {readFile, writeFile, mkdtemp, rm, access} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import assert from 'node:assert/strict';
const src = join(process.argv[2], 'src/daemon');
const image = await readFile(join(src,'session-images.ts'),'utf8');
const predicate = image.split('\n').find(line => line.startsWith('export const object ='));
assert.ok(predicate);
const code = (await readFile(join(src,'openai-session-files.ts'),'utf8'))
  .replace(/^import .* from "\.\/session-images.js";$/m, predicate);
const tmp = await mkdtemp(join(tmpdir(),'cache-replay-'));
try {
  const file = join(tmp,'cache.json');
  const js = stripTypeScriptTypes(code,{mode:'transform'});
  const {OpenAISessionFiles} = await import('data:text/javascript;base64,' + Buffer.from(js).toString('base64'));
  const cache = new OpenAISessionFiles(tmp);
  const entry = JSON.stringify({id:'file-new',bytes:7,expiresAt:1,verifiedAt:1});
  await writeFile(file,entry);
  await cache.invalidate([{path:file,id:'file-old'}]);
  assert.equal(await readFile(file,'utf8'), entry);
  await cache.invalidate([{path:file,id:'file-new'}]);
  await assert.rejects(access(file),{code:'ENOENT'});
  console.log('PASS stale rejection preserved replacement and current rejection removed it');
} finally {
  await rm(tmp,{recursive:true,force:true});
}
