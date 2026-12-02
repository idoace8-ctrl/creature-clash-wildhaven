import { chromium } from 'playwright';
import fs from 'node:fs';

const failures = [];
const consoleErrors = [];
const pageErrors = [];
const consoleMessages = [];
const browser = await chromium.launch({
  headless: true,
  args: [
    '--no-sandbox',
    '--disable-dev-shm-usage',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
    '--use-gl=angle',
    '--use-angle=swiftshader',
  ],
});

let page;
try {
  page = await browser.newPage({
    viewport: { width: 1280, height: 720 },
    deviceScaleFactor: 1,
  });

  const worldReadyPromise = new Promise((resolve, reject) => {
    const timeout = setTimeout(() => {
      page.off('console', onWorldReady);
      reject(new Error('Generated Emerald Meadows GLB did not finish loading.'));
    }, 30_000);
    const onWorldReady = (message) => {
      const value = message.text();
      if (value.includes('[WILDHAVEN] Emerald Meadows loaded:')) {
        clearTimeout(timeout);
        page.off('console', onWorldReady);
        resolve(value);
      }
    };
    page.on('console', onWorldReady);
  });

  const vfxReadyPromise = new Promise((resolve, reject) => {
    const ready = new Set();
    const timeout = setTimeout(() => {
      page.off('console', onVfxReady);
      reject(new Error('Both Zephyra ability VFX assets did not load.'));
    }, 30_000);
    const onVfxReady = (message) => {
      const value = message.text();
      if (value.includes('Zephyra wind VFX loaded.')) ready.add('wind');
      if (value.includes('Zephyra bond VFX loaded.')) ready.add('bond');
      if (ready.size === 2) {
        clearTimeout(timeout);
        page.off('console', onVfxReady);
        resolve([...ready]);
      }
    };
    page.on('console', onVfxReady);
  });

  await page.addInitScript(() => {
    window.__wildhavenRafFrames = 0;
    const original = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (callback) => original((timestamp) => {
      window.__wildhavenRafFrames = (window.__wildhavenRafFrames ?? 0) + 1;
      callback(timestamp);
    });
  });
  page.on('pageerror', (error) => pageErrors.push(error.message));
  page.on('console', (message) => {
    const value = message.text();
    consoleMessages.push(value);
    if (message.type() === 'error') consoleErrors.push(value);
  });
  page.on('requestfailed', (request) => {
    failures.push(`${request.method()} ${request.url()}: ${request.failure()?.errorText ?? 'request failed'}`);
  });

  await page.bringToFront();
  const response = await page.goto('http://127.0.0.1:4173/', {
    waitUntil: 'domcontentloaded',
    timeout: 30_000,
  });
  if (!response?.ok()) throw new Error(`Game page returned HTTP ${response?.status() ?? 'no response'}`);

  await Promise.all([
    page.waitForFunction(
      () => document.getElementById('loading-overlay')?.classList.contains('hidden') === true,
      null,
      { timeout: 20_000 },
    ),
    page.waitForFunction(
      () => document.getElementById('zephyra-actions')?.classList.contains('hidden') === false,
      null,
      { timeout: 30_000 },
    ),
    page.waitForFunction(
      () => document.getElementById('status-readout')?.textContent?.includes('Zephyra eşlik ediyor') === true,
      null,
      { timeout: 30_000 },
    ),
    worldReadyPromise,
    vfxReadyPromise,
  ]);

  const worldReady = true;
  const vfxReady = true;

  const canvas = page.locator('#renderCanvas');
  const canvasBox = await canvas.boundingBox();
  if (!canvasBox || canvasBox.width < 600 || canvasBox.height < 300) {
    throw new Error('Babylon canvas did not acquire a valid visible size.');
  }

  // Wait for at least one full HUD sampling interval after the WebGL scene has started.
  await page.waitForFunction(
    () => {
      const value = document.getElementById('fps-readout')?.textContent ?? '';
      return /^FPS: [1-9][0-9]*$/.test(value);
    },
    null,
    { timeout: 10_000 },
  );
  const fpsText = await page.locator('#fps-readout').textContent();

  const bondActivation = page.waitForEvent('console', {
    predicate: (message) => message.text().includes('Zephyra bond VFX activated.'),
    timeout: 5_000,
  });
  await page.locator('#zephyra-bond-button').click();
  await bondActivation;

  const windActivation = page.waitForEvent('console', {
    predicate: (message) => message.text().includes('Zephyra wind VFX activated.'),
    timeout: 5_000,
  });
  await page.locator('#zephyra-glide-button').click();
  await windActivation;

  const fatalVisible = await page.locator('#fatal-overlay').evaluate(
    (element) => !element.classList.contains('hidden'),
  );
  if (fatalVisible) throw new Error('Fatal startup overlay became visible.');

  if (pageErrors.length > 0) failures.push(...pageErrors.map((error) => `pageerror: ${error}`));
  if (consoleErrors.length > 0) failures.push(...consoleErrors.map((error) => `console: ${error}`));

  await page.screenshot({ path: 'runtime-smoke.png', fullPage: false });
  console.log(JSON.stringify({
    result: failures.length === 0 ? 'passed' : 'failed',
    canvas: { width: Math.round(canvasBox.width), height: Math.round(canvasBox.height) },
    fps: fpsText,
    zephyra: 'loaded',
    worldReady: Boolean(worldReady),
    vfxReady: Boolean(vfxReady),
    effectsActivated: ['bond', 'wind'],
    consoleMessages: consoleMessages.filter((message) => message.includes('[WILDHAVEN]')),
    failures,
  }, null, 2));

  if (failures.length > 0) process.exitCode = 1;
} catch (error) {
  console.error(error instanceof Error ? error.stack : String(error));
  const diagnostics = page ? await page.evaluate(() => {
    const canvas = document.getElementById('renderCanvas');
    const gl = canvas?.getContext('webgl2');
    return {
      visibility: document.visibilityState,
      hidden: document.hidden,
      fps: document.getElementById('fps-readout')?.textContent ?? null,
      status: document.getElementById('status-readout')?.textContent ?? null,
      canvas: canvas ? { width: canvas.width, height: canvas.height, clientWidth: canvas.clientWidth, clientHeight: canvas.clientHeight } : null,
      rafFrames: window.__wildhavenRafFrames ?? null,
      gl: gl ? {
        version: gl.getParameter(gl.VERSION),
        renderer: gl.getParameter(gl.RENDERER),
      } : null,
    };
  }).catch((diagnosticError) => String(diagnosticError)) : null;
  console.error('Runtime diagnostics:', diagnostics);
  console.error('Browser console:', consoleMessages.slice(-30));
  console.error('Console errors:', consoleErrors);
  console.error('Page errors:', pageErrors);
  process.exitCode = 1;
} finally {
  await browser.close();
}
