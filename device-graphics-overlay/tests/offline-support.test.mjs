import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

test('PWA manifest uses a relative scope compatible with GitHub Pages', () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(root, 'public/manifest.webmanifest'), 'utf8'));
  assert.equal(manifest.start_url, './');
  assert.equal(manifest.scope, './');
  assert.equal(manifest.display, 'standalone');
  assert.ok(manifest.icons.length > 0);
});

test('the service worker caches the application shell and offers offline navigation fallback', () => {
  const worker = fs.readFileSync(path.join(root, 'public/sw.js'), 'utf8');
  assert.ok(worker.includes("cache.add('./index.html')"));
  assert.ok(worker.includes("event.request.mode === 'navigate'"));
  assert.ok(worker.includes("cache.match('./index.html')"));
});

test('the production build creates a precache list from packaged assets', () => {
  const builder = fs.readFileSync(path.join(root, 'scripts/build-offline-cache.mjs'), 'utf8');
  assert.ok(builder.includes('await walk(output)'));
  assert.ok(builder.includes('const PRECACHE_URLS'));
  assert.ok(builder.includes('await cache.put(url, response)'));
});
