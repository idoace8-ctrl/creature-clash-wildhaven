import fs from 'node:fs/promises';
import path from 'node:path';

const repoRoot = process.cwd();
const appRoot = path.resolve(process.argv[2] ?? '');
if (!process.argv[2]) throw new Error('Usage: node scripts/patch-foundation-device-graphics.mjs <foundation-root>');

async function read(relative) {
  return fs.readFile(path.join(appRoot, relative), 'utf8');
}
async function write(relative, value) {
  const destination = path.join(appRoot, relative);
  await fs.mkdir(path.dirname(destination), { recursive: true });
  await fs.writeFile(destination, value, 'utf8');
}
function replaceOnce(source, from, to, label) {
  const index = source.indexOf(from);
  if (index < 0) throw new Error('Patch anchor not found: ' + label);
  if (source.indexOf(from, index + from.length) >= 0) throw new Error('Patch anchor ambiguous: ' + label);
  return source.slice(0, index) + to + source.slice(index + from.length);
}
async function copyOverlay(from, to) {
  const source = path.join(repoRoot, 'device-graphics-overlay', from);
  const destination = path.join(appRoot, to);
  await fs.mkdir(path.dirname(destination), { recursive: true });
  await fs.copyFile(source, destination);
}

const packageJson = JSON.parse(await read('package.json'));
if (packageJson.version !== '0.8.0') throw new Error('Expected the exact Foundation 0.8.0 source archive.');
packageJson.scripts.build = 'npm run typecheck && vite build && node scripts/build-offline-cache.mjs';
await write('package.json', JSON.stringify(packageJson, null, 2) + '\n');

await copyOverlay('src/core/GraphicsProfile.ts', 'src/core/GraphicsProfile.ts');
await copyOverlay('scripts/build-offline-cache.mjs', 'scripts/build-offline-cache.mjs');
await copyOverlay('tests/device-graphics.test.mjs', 'tests/device-graphics.test.mjs');
await copyOverlay('tests/offline-support.test.mjs', 'tests/offline-support.test.mjs');
await copyOverlay('public/.webmanifest', 'public/manifest.webmanifest');
await copyOverlay('public/sw.js', 'public/sw.js');
await copyOverlay('public/icons/wildhaven.svg', 'public/icons/wildhaven.svg');

let app = await read('src/app/GameApp.ts');
app = replaceOnce(app,
  "import { GAME_CONFIG } from '../core/GameConfig';",
  "import { GAME_CONFIG } from '../core/GameConfig';\nimport { getSavedDevicePreference, readDeviceSignals, resolveGraphicsProfile, saveDevicePreference, type DevicePreference, type GraphicsProfile } from '../core/GraphicsProfile';",
  'GameApp graphics import');
app = replaceOnce(app,
  '  private readonly engine: Engine;',
  '  private readonly graphicsPreference: DevicePreference;\n  private readonly graphicsProfile: GraphicsProfile;\n  private readonly graphicsProfileSelect: HTMLSelectElement;\n  private readonly graphicsProfileApplyButton: HTMLButtonElement;\n  private readonly graphicsProfileDescription: HTMLElement;\n  private readonly graphicsProfileChangeCallback: () => void;\n  private readonly graphicsProfileApplyCallback: () => void;\n  private readonly engine: Engine;',
  'GameApp graphics fields');
app = replaceOnce(app,
  '  constructor(canvas: HTMLCanvasElement) {\n    this.hud = new Hud();',
  '  constructor(canvas: HTMLCanvasElement) {\n    this.graphicsPreference = getSavedDevicePreference();\n    this.graphicsProfile = resolveGraphicsProfile(this.graphicsPreference, readDeviceSignals());\n    document.documentElement.dataset.device = this.graphicsProfile.deviceClass;\n    document.documentElement.dataset.graphicsQuality = this.graphicsProfile.tier;\n    this.hud = new Hud();',
  'GameApp graphics profile initialization');
app = replaceOnce(app,
  '    this.engine.setHardwareScalingLevel(Math.min(1.5, Math.max(1, window.devicePixelRatio / 1.5)));',
  '    this.engine.setHardwareScalingLevel(this.graphicsProfile.hardwareScalingLevel);',
  'Engine hardware scaling');
app = replaceOnce(app,
  '    this.world = createWildhavenWorld(this.scene);',
  '    this.world = createWildhavenWorld(this.scene, this.graphicsProfile);',
  'World graphics profile');
app = replaceOnce(app,
  '    this.camera.upperRadiusLimit = GAME_CONFIG.cameraMaxRadius;',
  '    this.camera.upperRadiusLimit = GAME_CONFIG.cameraMaxRadius;\n    if (this.graphicsProfile.cameraMaxZ !== null) this.camera.maxZ = this.graphicsProfile.cameraMaxZ;',
  'Camera render distance');
app = replaceOnce(app,
  '    this.effects = new AquorisVisualEffects(this.scene);',
  '    this.effects = new AquorisVisualEffects(this.scene, this.graphicsProfile.effectMultiplier, this.graphicsProfile.maxActiveEffects);',
  'Aquoris effects profile');
app = replaceOnce(app,
  "    this.pauseButton = requiredButton('pause-button');\n    this.resumeButton = requiredButton('resume-button');",
  "    this.pauseButton = requiredButton('pause-button');\n    this.resumeButton = requiredButton('resume-button');\n    this.graphicsProfileSelect = requiredSelect('graphics-profile-select');\n    this.graphicsProfileApplyButton = requiredButton('graphics-profile-apply');\n    this.graphicsProfileDescription = requiredElement('graphics-profile-description');\n    this.graphicsProfileSelect.value = this.graphicsPreference;\n    this.syncGraphicsProfileControls();\n    this.graphicsProfileChangeCallback = () => this.syncGraphicsProfileControls();\n    this.graphicsProfileApplyCallback = () => this.applyGraphicsPreference();\n    this.graphicsProfileSelect.addEventListener('change', this.graphicsProfileChangeCallback);\n    this.graphicsProfileApplyButton.addEventListener('click', this.graphicsProfileApplyCallback);",
  'Graphics settings UI wiring');
app = replaceOnce(app,
  "    this.resumeButton.removeEventListener('click', this.resumeCallback);",
  "    this.resumeButton.removeEventListener('click', this.resumeCallback);\n    this.graphicsProfileSelect.removeEventListener('change', this.graphicsProfileChangeCallback);\n    this.graphicsProfileApplyButton.removeEventListener('click', this.graphicsProfileApplyCallback);",
  'Graphics settings listener cleanup');
app = replaceOnce(app,
  "    this.hud.setStatus(saved ? 'Kayıt yüklendi · Wildhaven keşfine devam et' : 'WASD / joystick ile hareket et · Aquoris destek yeteneklerini dene');",
  "    this.hud.setStatus(this.graphicsProfile.deviceClass === 'desktop'\n      ? (saved ? 'Kayıt yüklendi · Bilgisayar yüksek kalite modu' : 'WASD ile hareket · Shift koş · Fare ile kamerayı döndür')\n      : (saved ? 'Kayıt yüklendi · Wildhaven keşfine devam et' : 'WASD / joystick ile hareket et · Aquoris destek yeteneklerini dene'));",
  'Device-aware startup hint');
app = replaceOnce(app,
  '  private setPaused(paused: boolean): void {',
  "  private syncGraphicsProfileControls(): void {\n    const preference = this.graphicsProfileSelect.value as DevicePreference;\n    const descriptions: Record<DevicePreference, string> = {\n      auto: 'Cihaz otomatik algılanır. Telefonda mevcut ayarlar korunur; bilgisayarda geliştirilmiş kalite açılır.',\n      mobile: 'Telefon profili: mevcut mobil çözünürlük, gölge ve efekt ayarları korunur.',\n      desktop: 'Bilgisayar profili: yüksek çözünürlüklü gölgeler, daha uzak çizim, ek çevre ayrıntıları ve yoğun efektler.',\n    };\n    this.graphicsProfileDescription.textContent = descriptions[preference];\n    this.graphicsProfileApplyButton.disabled = preference === this.graphicsPreference;\n  }\n\n  private applyGraphicsPreference(): void {\n    const preference = this.graphicsProfileSelect.value as DevicePreference;\n    if (preference === this.graphicsPreference) return;\n    this.saveGame();\n    saveDevicePreference(preference);\n    this.graphicsProfileApplyButton.disabled = true;\n    this.graphicsProfileDescription.textContent = 'Grafik tercihi kaydedildi. Oyun yeni profille yeniden açılıyor…';\n    window.location.reload();\n  }\n\n  private setPaused(paused: boolean): void {",
  'Graphics preference methods');
app = replaceOnce(app,
  'function requiredButton(id: string): HTMLButtonElement {',
  "function requiredSelect(id: string): HTMLSelectElement {\n  const element = document.getElementById(id);\n  if (!(element instanceof HTMLSelectElement)) throw new Error('Seçim alanı bulunamadı: #' + id);\n  return element;\n}\n\nfunction requiredButton(id: string): HTMLButtonElement {",
  'HTML select helper');
await write('src/app/GameApp.ts', app);

let world = await read('src/world/WildhavenWorld.ts');
world = replaceOnce(world,
  "import { GAME_CONFIG } from '../core/GameConfig';",
  "import type { GraphicsProfile } from '../core/GraphicsProfile';",
  'World graphics import');
world = replaceOnce(world,
  'export function createWildhavenWorld(scene: Scene): WildhavenWorld {',
  'export function createWildhavenWorld(scene: Scene, profile: GraphicsProfile): WildhavenWorld {',
  'World profile parameter');
world = replaceOnce(world,
  '  const shadows = new ShadowGenerator(GAME_CONFIG.shadowMapSize, sun);\n  shadows.useBlurExponentialShadowMap = true;\n  shadows.blurKernel = 20;',
  "  const shadows = new ShadowGenerator(profile.shadowMapSize, sun);\n  shadows.useBlurExponentialShadowMap = true;\n  shadows.blurKernel = profile.shadowBlurKernel;\n  if (profile.deviceClass === 'desktop') {\n    scene.fogMode = Scene.FOGMODE_EXP2;\n    scene.fogDensity = profile.fogDensity;\n    scene.fogColor = new Color3(0.46, 0.64, 0.69);\n  }",
  'Adaptive shadows and atmosphere');
world = replaceOnce(world,
  '  treeSpots.forEach(([x, z, scale], index) => {',
  "  const extraTreeSpots: Array<[number, number, number]> = [\n    [-31,-14,.92],[-30,15,.98],[-28,27,.84],[-8,31,.88],[7,-31,.92],[29,-23,.96],\n    [31,13,.9],[27,28,.86],[-23,-29,.88],[18,31,.92],[-32,1,.86],[2,34,.82],\n    [33,-4,.84],[-5,-33,.9],[22,-31,.86],[-32,23,.9],[34,22,.84],[-18,33,.86],\n  ];\n  const allTreeSpots = [...treeSpots, ...extraTreeSpots.slice(0, profile.extraTreeCount)];\n  allTreeSpots.forEach(([x, z, scale], index) => {",
  'Desktop tree scatter');
world = replaceOnce(world,
  '    shadows.addShadowCaster(crown);\n    obstacles.push({ x, z, radius: 0.72 * scale });',
  "    shadows.addShadowCaster(crown);\n    if (profile.extraEnvironmentDetail) {\n      const sideCrown = MeshBuilder.CreateSphere('tree-crown-side-' + index, { diameter: 1.55 * scale, segments: profile.tier === 'desktop-high' ? 9 : 7 }, scene);\n      sideCrown.position = new Vector3(x + 0.58 * scale, 2.72 * scale, z + 0.08 * scale);\n      sideCrown.scaling = new Vector3(1, 0.78, 0.92);\n      sideCrown.material = leaves;\n      shadows.addShadowCaster(sideCrown);\n    }\n    obstacles.push({ x, z, radius: 0.72 * scale });",
  'Layered desktop tree canopy');
world = replaceOnce(world,
  '  rockSpots.forEach(([x, z, scale], index) => {',
  "  const extraRockSpots: Array<[number, number, number]> = [\n    [-30,-24,.82],[-29,18,.9],[-15,31,.78],[13,-31,.84],[31,-16,.92],[30,27,.8],\n    [3,34,.82],[-33,5,.78],[23,32,.84],[-8,-33,.8],[34,5,.82],[-26,-31,.86],\n  ];\n  const allRockSpots = [...rockSpots, ...extraRockSpots.slice(0, profile.extraRockCount)];\n  allRockSpots.forEach(([x, z, scale], index) => {",
  'Desktop rock scatter');
world = replaceOnce(world,
  '  for (let i = 0; i < 18; i += 1) {\n    const x = ((i * 13) % 31) - 15.5;\n    const z = ((i * 17) % 37) - 18.5;',
  '  for (let i = 0; i < profile.extraFlowerCount; i += 1) {\n    const xSpan = profile.extraEnvironmentDetail ? 69 : 31;\n    const zSpan = profile.extraEnvironmentDetail ? 71 : 37;\n    const x = ((i * 13) % xSpan) - xSpan / 2;\n    const z = ((i * 17) % zSpan) - zSpan / 2;',
  'Adaptive flower scatter');
world = replaceOnce(world,
  '    bloom.material = flower;\n  }\n\n  return {',
  "    bloom.material = flower;\n  }\n\n  for (let i = 0; i < profile.extraShrubCount; i += 1) {\n    const x = ((i * 19) % 65) - 32.5;\n    const z = ((i * 23) % 67) - 33.5;\n    if (Math.abs(x) < 5 || obstacles.some((item) => Math.hypot(item.x - x, item.z - z) < item.radius + 1.4)) continue;\n    const shrub = MeshBuilder.CreateSphere('meadow-shrub-' + i, { diameter: 0.92 + (i % 4) * 0.12, segments: profile.tier === 'desktop-high' ? 10 : 8 }, scene);\n    shrub.position = new Vector3(x, 0.34, z);\n    shrub.scaling = new Vector3(1.15, 0.72, 0.95);\n    shrub.material = leaves;\n    shrub.isPickable = false;\n  }\n\n  return {",
  'Desktop shrub scatter');
await write('src/world/WildhavenWorld.ts', world);

let effects = await read('src/gameplay/AquorisVisualEffects.ts');
effects = replaceOnce(effects,
  '  constructor(private readonly scene: Scene) {',
  '  constructor(private readonly scene: Scene, private readonly effectMultiplier = 1, private readonly maxActiveEffects = 32) {',
  'VFX profile constructor');
effects = replaceOnce(effects,
  '    for (let index = 0; index < 9; index += 1) {',
  '    const particleCount = Math.max(1, Math.round(9 * this.effectMultiplier));\n    for (let index = 0; index < particleCount; index += 1) {',
  'Heal effect count');
effects = replaceOnce(effects,
  "      this.create('heal', this.healMaterial, origin, origin, index * (Math.PI * 2 / 9), 1.25, 0.17);",
  "      this.create('heal', this.healMaterial, origin, origin, index * (Math.PI * 2 / particleCount), 1.25, 0.17);",
  'Heal effect distribution');
effects = replaceOnce(effects,
  '    for (let index = 0; index < 4; index += 1) {',
  '    const particleCount = Math.max(1, Math.round(4 * this.effectMultiplier));\n    for (let index = 0; index < particleCount; index += 1) {',
  'Water pulse effect count');
effects = replaceOnce(effects,
  "      this.create('pulse', this.pulseMaterial, start, end, index * 0.13, 0.95, 0.22 - index * 0.025);",
  "      this.create('pulse', this.pulseMaterial, start, end, index * 0.13, 0.95, 0.22 - index * 0.012);",
  'Water pulse distribution');
effects = replaceOnce(effects,
  '    const mesh = MeshBuilder.CreateSphere(',
  '    if (this.effects.length >= this.maxActiveEffects) return;\n    const mesh = MeshBuilder.CreateSphere(',
  'VFX effect cap');
await write('src/gameplay/AquorisVisualEffects.ts', effects);

let html = await read('index.html');
html = replaceOnce(html,
  '    <meta name="theme-color" content="#101b18" />',
  '    <meta name="theme-color" content="#101b18" />\n    <link rel="manifest" href="./manifest.webmanifest" />\n    <link rel="icon" href="./icons/wildhaven.svg" type="image/svg+xml" />',
  'PWA links');
html = replaceOnce(html,
  '        <div id="status-readout">Keşfe hazır</div>',
  '        <div id="status-readout">Keşfe hazır</div>\n        <div id="desktop-controls-hint">WASD HAREKET · SHIFT KOŞ · FARE KAMERA</div>',
  'Desktop input hint');
html = replaceOnce(html,
  '          <p>Keşfe devam etmeye hazır olduğunda geri dön.</p>\n          <button id="resume-button" type="button">DEVAM ET</button>',
  '          <p>Keşfe devam etmeye hazır olduğunda geri dön.</p>\n          <div class="graphics-profile-settings">\n            <label for="graphics-profile-select">GRAFİK PROFİLİ</label>\n            <select id="graphics-profile-select">\n              <option value="auto">Otomatik algıla</option>\n              <option value="mobile">Telefon · Dengeli</option>\n              <option value="desktop">Bilgisayar · Yüksek kalite</option>\n            </select>\n            <p id="graphics-profile-description">Cihaz otomatik algılanır.</p>\n            <button id="graphics-profile-apply" type="button" disabled>AYARI UYGULA</button>\n          </div>\n          <div class="offline-note">Çevrimdışı oyun: İlk açılışta internet gerekir. Dosyalar önbelleğe alındıktan sonra aynı tarayıcıda internetsiz açılabilir.</div>\n          <button id="resume-button" type="button">DEVAM ET</button>',
  'Pause graphics and offline settings');
await write('index.html', html);

let css = await read('src/styles.css');
css += '\n/* Device-aware desktop presentation; the phone layout above stays unchanged. */\n' +
  '#desktop-controls-hint{display:none;align-self:flex-end;margin-left:12px;padding:8px 11px;border:1px solid rgba(226,220,190,.2);border-radius:999px;background:rgba(13,25,21,.68);color:rgba(240,238,222,.82);font-size:10px;letter-spacing:.12em}\n' +
  ':root[data-device="desktop"] #joystick-base,:root[data-device="desktop"] #sprint-button{display:none}\n' +
  ':root[data-device="desktop"] #desktop-controls-hint{display:inline-flex}\n' +
  ':root[data-device="desktop"] .party-panel{width:310px;padding:13px 15px}\n' +
  ':root[data-device="desktop"] .target-panel{width:270px;padding:12px 14px}\n' +
  ':root[data-device="desktop"] .party-heading,:root[data-device="desktop"] .target-heading{font-size:9px}\n' +
  ':root[data-device="desktop"] .companion-line{font-size:8px}\n' +
  '.graphics-profile-settings{display:grid;gap:8px;margin:18px 0 12px;padding:14px;border:1px solid rgba(190,226,218,.22);border-radius:14px;background:rgba(7,18,17,.5);text-align:left}\n' +
  '.graphics-profile-settings label{color:#d8c48d;font-size:9px;font-weight:900;letter-spacing:.16em}\n' +
  '.graphics-profile-settings select{width:100%;min-height:42px;padding:0 12px;border:1px solid rgba(226,220,190,.3);border-radius:10px;background:#182a23;color:#f4f1e7;font:inherit;font-size:12px}\n' +
  '.graphics-profile-settings p,.offline-note{margin:0;color:#c3d0c7;font-size:10px;line-height:1.5}\n' +
  '.graphics-profile-settings button:disabled{opacity:.4;cursor:not-allowed}\n' +
  '.offline-note{margin:0 0 12px;color:#aebfb6}\n' +
  '@media(max-width:760px){#desktop-controls-hint{display:none!important}.graphics-profile-settings{padding:11px;margin:12px 0 9px}}\n';
await write('src/styles.css', css);

let main = await read('src/main.ts');
main = replaceOnce(main,
  'try {\n  boot();',
  "function registerOfflineSupport(): void {\n  if (!('serviceWorker' in navigator)) return;\n  if (location.protocol !== 'https:' && location.hostname !== 'localhost') return;\n  window.addEventListener('load', () => {\n    void navigator.serviceWorker.register('./sw.js', { scope: './' })\n      .then((registration) => console.info('[WILDHAVEN] Offline cache registered:', registration.scope))\n      .catch((error: unknown) => console.warn('[WILDHAVEN] Offline cache registration failed:', error));\n  });\n}\n\nregisterOfflineSupport();\n\ntry {\n  boot();",
  'Service worker registration');
await write('src/main.ts', main);

let contract = await read('tests/project-contract.test.mjs');
contract = replaceOnce(contract,
  "    'loading-overlay', 'fatal-overlay',",
  "    'loading-overlay', 'fatal-overlay', 'desktop-controls-hint',\n    'graphics-profile-select', 'graphics-profile-description', 'graphics-profile-apply',",
  'Graphics settings DOM contract');
await write('tests/project-contract.test.mjs', contract);

// Keep the Babylon 9 SceneLoader signature consistent with the existing Pages build fix.
for (const relative of [
  'src/creatures/AquorisAsset.ts',
  'src/creatures/PyroclawAsset.ts',
  'src/creatures/ZephyraCompanion.ts',
]) {
  let source = await read(relative);
  const oldCall = 'SceneLoader.LoadAssetContainerAsync(ASSET_URL, scene)';
  const newCall = "SceneLoader.LoadAssetContainerAsync('', ASSET_URL, scene)";
  if (!source.includes(oldCall)) throw new Error('Expected Babylon loader call missing: ' + relative);
  source = source.replaceAll(oldCall, newCall);
  await write(relative, source);
}

// TypeScript 7 requires a declaration for Vite's CSS side-effect import.
await write('src/vite-env.d.ts', '/// <reference types="vite/client" />\\n');

console.log('Foundation 0.8 desktop/mobile graphics and offline patch applied.');
