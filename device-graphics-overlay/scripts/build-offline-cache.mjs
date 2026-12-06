import fs from 'node:fs/promises';
import path from 'node:path';

const output = path.resolve('dist');

async function walk(folder) {
  const entries = await fs.readdir(folder, { withFileTypes: true });
  const files = [];
  for (const entry of entries) {
    const absolute = path.join(folder, entry.name);
    if (entry.isDirectory()) files.push(...await walk(absolute));
    else if (entry.isFile()) files.push(absolute);
  }
  return files;
}

const files = await walk(output);
const urls = files
  .map((file) => './' + path.relative(output, file).split(path.sep).join('/'))
  .filter((url) => url !== './sw.js' && !url.endsWith('.map'));
if (!urls.includes('./index.html')) urls.unshift('./index.html');

const source = [
  "const CACHE_NAME = 'wildhaven-offline-0.8-device-graphics-v1';",
  'const PRECACHE_URLS = ' + JSON.stringify(urls) + ';',
  "self.addEventListener('install', (event) => {",
  '  event.waitUntil((async () => {',
  '    const cache = await caches.open(CACHE_NAME);',
  "    await cache.add('./index.html');",
  '    await Promise.allSettled(PRECACHE_URLS.map(async (url) => {',
  '      try {',
  "        const response = await fetch(url, { cache: 'reload' });",
  '        if (response.ok) await cache.put(url, response);',
  '      } catch {',
  '        // Keep the offline shell available if a non-critical asset fails.',
  '      }',
  '    }));',
  '    await self.skipWaiting();',
  '  })());',
  '});',
  "self.addEventListener('activate', (event) => {",
  '  event.waitUntil((async () => {',
  '    const keys = await caches.keys();',
  '    await Promise.all(keys.filter((key) => key.startsWith(\'wildhaven-offline-\') && key !== CACHE_NAME)',
  '      .map((key) => caches.delete(key)));',
  '    await self.clients.claim();',
  '  })());',
  '});',
  "self.addEventListener('fetch', (event) => {",
  "  if (event.request.method !== 'GET') return;",
  '  const requestUrl = new URL(event.request.url);',
  '  if (requestUrl.origin !== self.location.origin) return;',
  '  event.respondWith((async () => {',
  '    const cache = await caches.open(CACHE_NAME);',
  '    const cached = await cache.match(event.request);',
  "    if (event.request.mode !== 'navigate' && cached) return cached;",
  '    try {',
  '      const response = await fetch(event.request);',
  '      if (response.ok) await cache.put(event.request, response.clone());',
  '      return response;',
  '    } catch {',
  '      if (cached) return cached;',
  "      if (event.request.mode === 'navigate') return (await cache.match('./index.html')) || Response.error();",
  '      return Response.error();',
  '    }',
  '  })());',
  '});',
].join('\n');

await fs.writeFile(path.join(output, 'sw.js'), source, 'utf8');
console.log('[WILDHAVEN] Offline precache manifest generated for ' + urls.length + ' files.');
