#!/usr/bin/env python3
"""Apply the isolated PC/mobile graphics-profile patch to Foundation 0.8."""
from __future__ import annotations
import argparse
from pathlib import Path

def replace_once(path: Path, source: str, old: str, new: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one patch anchor, found {count}: {old[:90]!r}")
    return source.replace(old, new, 1)

def patch_file(root: Path, relative: str, changes: list[tuple[str, str]]) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    for old, new in changes:
        source = replace_once(path, source, old, new)
    path.write_text(source, encoding="utf-8")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, required=True)
    args = parser.parse_args()
    root = args.project.resolve()
    if (root / "src/graphics/GraphicsProfile.ts").exists():
        raise SystemExit("Graphics profile patch already exists; refusing to apply it twice.")

    graphics_source = r'''export type GraphicsMode = 'auto' | 'mobile' | 'desktop';
export type GraphicsPlatform = 'mobile' | 'desktop';
export type GraphicsTier = 'mobile' | 'performance' | 'balanced' | 'quality';

export interface GraphicsProbe {
  userAgent?: string;
  userAgentMobile?: boolean;
  coarsePointer?: boolean;
  minViewportDimension?: number;
  cpuCores?: number;
  deviceMemoryGb?: number;
  maxTextureSize?: number;
}

export interface GraphicsProfile {
  mode: GraphicsMode;
  platform: GraphicsPlatform;
  tier: GraphicsTier;
  badge: string;
  description: string;
  hardwareScalingLevel: number | null;
  shadowMapSize: number;
  shadowBlurKernel: number;
  cameraRadius: number;
  cameraMinRadius: number;
  cameraMaxRadius: number;
  renderDistance: number | null;
  fogDensity: number;
  fxaaEnabled: boolean;
  bloomEnabled: boolean;
  environmentDensity: number;
}

const STORAGE_KEY = 'wildhaven.graphics.mode';

export function resolveGraphicsProfile(mode: GraphicsMode = 'auto', probe: GraphicsProbe = {}): GraphicsProfile {
  const userAgent = probe.userAgent ?? readUserAgent();
  const uaMobile = probe.userAgentMobile ?? /Android|iPhone|iPad|iPod|Mobile|Windows Phone/i.test(userAgent);
  const coarsePointer = probe.coarsePointer ?? readCoarsePointer();
  const minViewportDimension = probe.minViewportDimension ?? readMinViewportDimension();
  const detectedMobile = uaMobile || (coarsePointer && minViewportDimension > 0 && minViewportDimension <= 700);
  const platform: GraphicsPlatform = mode === 'mobile'
    ? 'mobile'
    : mode === 'desktop'
      ? 'desktop'
      : detectedMobile ? 'mobile' : 'desktop';

  if (platform === 'mobile') {
    return {
      mode, platform, tier: 'mobile',
      badge: 'TELEFON · STANDART',
      description: 'Telefon profili: mevcut çizim kalitesi ve performans ayarları korunur.',
      hardwareScalingLevel: null,
      shadowMapSize: 1024,
      shadowBlurKernel: 20,
      cameraRadius: 11.5,
      cameraMinRadius: 8,
      cameraMaxRadius: 16,
      renderDistance: null,
      fogDensity: 0,
      fxaaEnabled: false,
      bloomEnabled: false,
      environmentDensity: 0,
    };
  }

  const cpuCores = Math.max(1, probe.cpuCores ?? readCpuCores());
  const memoryGb = Math.max(1, probe.deviceMemoryGb ?? readDeviceMemory());
  const maxTextureSize = Math.max(1024, probe.maxTextureSize ?? 4096);
  const tier: Exclude<GraphicsTier, 'mobile'> = cpuCores <= 2 || memoryGb <= 2 || maxTextureSize < 4096
    ? 'performance'
    : cpuCores >= 8 && memoryGb >= 8 && maxTextureSize >= 8192
      ? 'quality'
      : 'balanced';

  if (tier === 'performance') {
    return {
      mode, platform, tier,
      badge: 'BİLGİSAYAR · PERFORMANS',
      description: 'Daha mütevazı bilgisayarlar için güvenli profil: temel kalite korunur, çizim mesafesi telefondan biraz uzundur.',
      hardwareScalingLevel: 1.05,
      shadowMapSize: 1024,
      shadowBlurKernel: 20,
      cameraRadius: 12,
      cameraMinRadius: 8,
      cameraMaxRadius: 17,
      renderDistance: 125,
      fogDensity: 0,
      fxaaEnabled: false,
      bloomEnabled: false,
      environmentDensity: 0.5,
    };
  }

  if (tier === 'balanced') {
    return {
      mode, platform, tier,
      badge: 'BİLGİSAYAR · DENGELİ',
      description: 'Bilgisayar profili: daha uzak görüş, yüksek çözünürlüklü gölgeler, daha yoğun çevre ve kenar yumuşatma.',
      hardwareScalingLevel: 0.94,
      shadowMapSize: 2048,
      shadowBlurKernel: 24,
      cameraRadius: 13.2,
      cameraMinRadius: 8,
      cameraMaxRadius: 19,
      renderDistance: 185,
      fogDensity: 0.0011,
      fxaaEnabled: true,
      bloomEnabled: false,
      environmentDensity: 1,
    };
  }

  return {
    mode, platform, tier,
    badge: 'BİLGİSAYAR · KALİTE',
    description: 'Güçlü bilgisayar profili: daha net görüntü, yumuşak gölgeler, daha uzak görüş, sinematik ışık parlaması ve daha zengin çevre.',
    hardwareScalingLevel: 0.84,
    shadowMapSize: 2048,
    shadowBlurKernel: 32,
    cameraRadius: 14,
    cameraMinRadius: 8,
    cameraMaxRadius: 22,
    renderDistance: 240,
    fogDensity: 0.00085,
    fxaaEnabled: true,
    bloomEnabled: true,
    environmentDensity: 2,
  };
}

export function readGraphicsMode(): GraphicsMode {
  try {
    const value = window.localStorage.getItem(STORAGE_KEY);
    return value === 'mobile' || value === 'desktop' || value === 'auto' ? value : 'auto';
  } catch {
    return 'auto';
  }
}

export function saveGraphicsMode(mode: GraphicsMode): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, mode);
  } catch {
    // Private browsing or storage restrictions should never prevent the game from starting.
  }
}

function readUserAgent(): string {
  return typeof navigator === 'undefined' ? '' : navigator.userAgent;
}

function readCoarsePointer(): boolean {
  return typeof window !== 'undefined' && typeof window.matchMedia === 'function'
    ? window.matchMedia('(pointer: coarse)').matches
    : false;
}

function readMinViewportDimension(): number {
  if (typeof window === 'undefined') return 0;
  return Math.min(window.innerWidth || 0, window.innerHeight || 0);
}

function readCpuCores(): number {
  return typeof navigator === 'undefined' ? 4 : navigator.hardwareConcurrency || 4;
}

function readDeviceMemory(): number {
  if (typeof navigator === 'undefined') return 4;
  const extendedNavigator = navigator as Navigator & { deviceMemory?: number };
  return extendedNavigator.deviceMemory || 4;
}
'''
    (root / "src/graphics").mkdir(parents=True, exist_ok=True)
    (root / "src/graphics/GraphicsProfile.ts").write_text(graphics_source, encoding="utf-8")

    # Mirror the small Babylon.js 9.38 / Vite 8 compatibility fixes used by the official Pages build.
    loader_old = "SceneLoader.LoadAssetContainerAsync(ASSET_URL, scene)"
    loader_new = "SceneLoader.LoadAssetContainerAsync('', ASSET_URL, scene)"
    for relative in (
        "src/creatures/AquorisAsset.ts",
        "src/creatures/PyroclawAsset.ts",
        "src/creatures/ZephyraCompanion.ts",
    ):
        loader_path = root / relative
        loader_source = loader_path.read_text(encoding="utf-8")
        if loader_source.count(loader_old) != 1:
            raise SystemExit(f"{relative}: expected one legacy Babylon loader call")
        loader_path.write_text(loader_source.replace(loader_old, loader_new, 1), encoding="utf-8")
    (root / "src/vite-env.d.ts").write_text('/// <reference types="vite/client" />\\n', encoding="utf-8")

    patch_file(root, "src/app/GameApp.ts", [
        ("  Color4,\n  Engine,", "  Color3,\n  Color4,\n  Engine,"),
        ("} from '@babylonjs/core';\nimport { GAME_CONFIG }", "} from '@babylonjs/core';\nimport { DefaultRenderingPipeline } from '@babylonjs/core/PostProcesses/RenderPipeline/Pipelines/defaultRenderingPipeline';\nimport { GAME_CONFIG }"),
        ("import { InputManager } from '../input/InputManager';", "import { InputManager } from '../input/InputManager';\nimport { readGraphicsMode, resolveGraphicsProfile, saveGraphicsMode, type GraphicsMode, type GraphicsProfile } from '../graphics/GraphicsProfile';"),
        ("  private readonly camera: ArcRotateCamera;\n  private readonly world:", "  private readonly camera: ArcRotateCamera;\n  private readonly graphicsProfile: GraphicsProfile;\n  private readonly pipeline: DefaultRenderingPipeline | null;\n  private readonly world:"),
        ("  private readonly pauseButton: HTMLButtonElement;\n  private readonly resumeButton: HTMLButtonElement;", "  private readonly pauseButton: HTMLButtonElement;\n  private readonly resumeButton: HTMLButtonElement;\n  private readonly graphicsSettingsButton: HTMLButtonElement;\n  private readonly graphicsSettingsPanel: HTMLElement;\n  private readonly graphicsSettingsCloseButton: HTMLButtonElement;\n  private readonly graphicsModeOptions: HTMLElement;\n  private readonly graphicsProfileReadout: HTMLElement;\n  private readonly graphicsDeviceDescription: HTMLElement;"),
        ("  private readonly resumeCallback: () => void;\n", "  private readonly resumeCallback: () => void;\n  private readonly graphicsOpenCallback: () => void;\n  private readonly graphicsCloseCallback: () => void;\n  private readonly graphicsModeCallback: (event: Event) => void;\n  private graphicsSampleElapsed = 0;\n  private lowFpsWindows = 0;\n  private stableFpsWindows = 0;\n"),
        ("    this.engine.setHardwareScalingLevel(Math.min(1.5, Math.max(1, window.devicePixelRatio / 1.5)));\n\n    this.scene = new Scene(this.engine);\n    this.scene.clearColor = new Color4(0.48, 0.68, 0.78, 1);\n    this.world = createWildhavenWorld(this.scene);", "    const graphicsMode = readGraphicsMode();\n    this.graphicsProfile = resolveGraphicsProfile(graphicsMode, { maxTextureSize: this.engine.getCaps().maxTextureSize });\n    document.documentElement.dataset.wildhavenDevice = this.graphicsProfile.platform;\n    document.documentElement.dataset.wildhavenGraphics = this.graphicsProfile.tier;\n    const originalScaling = Math.min(1.5, Math.max(1, window.devicePixelRatio / 1.5));\n    this.engine.setHardwareScalingLevel(this.graphicsProfile.hardwareScalingLevel ?? originalScaling);\n\n    this.scene = new Scene(this.engine);\n    this.scene.clearColor = new Color4(0.48, 0.68, 0.78, 1);\n    if (this.graphicsProfile.fogDensity > 0) {\n      this.scene.fogMode = Scene.FOGMODE_EXP2;\n      this.scene.fogColor = new Color3(0.48, 0.68, 0.78);\n      this.scene.fogDensity = this.graphicsProfile.fogDensity;\n      this.scene.fogEnabled = true;\n    }\n    this.world = createWildhavenWorld(this.scene, this.graphicsProfile);"),
        ("      GAME_CONFIG.cameraRadius,", "      this.graphicsProfile.cameraRadius,"),
        ("    this.camera.lowerRadiusLimit = GAME_CONFIG.cameraMinRadius;\n    this.camera.upperRadiusLimit = GAME_CONFIG.cameraMaxRadius;", "    this.camera.lowerRadiusLimit = this.graphicsProfile.cameraMinRadius;\n    this.camera.upperRadiusLimit = this.graphicsProfile.cameraMaxRadius;\n    if (this.graphicsProfile.renderDistance !== null) {\n      this.camera.minZ = 0.1;\n      this.camera.maxZ = this.graphicsProfile.renderDistance;\n    }"),
        ("    this.scene.activeCamera = this.camera;\n\n    this.input", "    this.scene.activeCamera = this.camera;\n\n    if (this.graphicsProfile.fxaaEnabled || this.graphicsProfile.bloomEnabled) {\n      this.pipeline = new DefaultRenderingPipeline('wildhaven-desktop-quality', true, this.scene, [this.camera]);\n      this.pipeline.fxaaEnabled = this.graphicsProfile.fxaaEnabled;\n      this.pipeline.bloomEnabled = this.graphicsProfile.bloomEnabled;\n      if (this.graphicsProfile.bloomEnabled) {\n        this.pipeline.bloomThreshold = 0.82;\n        this.pipeline.bloomWeight = 0.14;\n        this.pipeline.bloomKernel = 32;\n      }\n    } else {\n      this.pipeline = null;\n    }\n\n    this.input"),
        ("    this.pauseButton = requiredButton('pause-button');\n    this.resumeButton = requiredButton('resume-button');", "    this.pauseButton = requiredButton('pause-button');\n    this.resumeButton = requiredButton('resume-button');\n    this.graphicsSettingsButton = requiredButton('graphics-settings-button');\n    this.graphicsSettingsPanel = requiredElement('graphics-settings-panel');\n    this.graphicsSettingsCloseButton = requiredButton('graphics-settings-close');\n    this.graphicsModeOptions = requiredElement('graphics-mode-options');\n    this.graphicsProfileReadout = requiredElement('graphics-profile-readout');\n    this.graphicsDeviceDescription = requiredElement('graphics-device-description');\n    this.graphicsProfileReadout.textContent = this.graphicsProfile.badge;\n    this.graphicsDeviceDescription.textContent = this.graphicsProfile.description;\n    this.graphicsModeOptions.querySelectorAll<HTMLButtonElement>('[data-graphics-mode]').forEach((button) => {\n      button.setAttribute('aria-pressed', String(button.dataset.graphicsMode === graphicsMode));\n    });"),
        ("    this.pauseCallback = () => this.setPaused(true);\n    this.resumeCallback = () => this.setPaused(false);", "    this.pauseCallback = () => this.setPaused(true);\n    this.resumeCallback = () => this.setPaused(false);\n    this.graphicsOpenCallback = () => {\n      this.graphicsSettingsPanel.classList.remove('hidden');\n      this.graphicsSettingsButton.setAttribute('aria-expanded', 'true');\n    };\n    this.graphicsCloseCallback = () => {\n      this.graphicsSettingsPanel.classList.add('hidden');\n      this.graphicsSettingsButton.setAttribute('aria-expanded', 'false');\n    };\n    this.graphicsModeCallback = (event) => this.onGraphicsModeSelected(event);"),
        ("    this.resumeButton.addEventListener('click', this.resumeCallback);", "    this.resumeButton.addEventListener('click', this.resumeCallback);\n    this.graphicsSettingsButton.addEventListener('click', this.graphicsOpenCallback);\n    this.graphicsSettingsCloseButton.addEventListener('click', this.graphicsCloseCallback);\n    this.graphicsModeOptions.addEventListener('click', this.graphicsModeCallback);"),
        ("    this.hud.setStatus(saved ? 'Kayıt yüklendi · Wildhaven keşfine devam et' : 'WASD / joystick ile hareket et · Aquoris destek yeteneklerini dene');", "    this.hud.setStatus(this.graphicsProfile.platform === 'desktop'\n      ? 'PC kontrolleri: WASD hareket · Shift koş · Fare ile kamerayı çevir'\n      : saved ? 'Kayıt yüklendi · Wildhaven keşfine devam et' : 'Joystick ile hareket et · Aquoris destek yeteneklerini dene');"),
        ("    this.resumeButton.removeEventListener('click', this.resumeCallback);", "    this.resumeButton.removeEventListener('click', this.resumeCallback);\n    this.graphicsSettingsButton.removeEventListener('click', this.graphicsOpenCallback);\n    this.graphicsSettingsCloseButton.removeEventListener('click', this.graphicsCloseCallback);\n    this.graphicsModeOptions.removeEventListener('click', this.graphicsModeCallback);"),
        ("    this.camera.detachControl();\n    this.player.dispose();", "    this.camera.detachControl();\n    this.pipeline?.dispose();\n    this.player.dispose();"),
        ("    this.scene.render();\n    this.hud.updateFps(this.engine.getFps(), deltaSeconds);", "    this.scene.render();\n    this.updateAdaptiveGraphics(deltaSeconds);\n    this.hud.updateFps(this.engine.getFps(), deltaSeconds);"),
        ("  private castHeal(): void {", "  private onGraphicsModeSelected(event: Event): void {\n    const target = event.target;\n    if (!(target instanceof Element)) return;\n    const button = target.closest<HTMLButtonElement>('button[data-graphics-mode]');\n    const mode = button?.dataset.graphicsMode;\n    if (mode !== 'auto' && mode !== 'mobile' && mode !== 'desktop') return;\n    this.saveGame();\n    saveGraphicsMode(mode as GraphicsMode);\n    window.location.reload();\n  }\n\n  /** Desktop-only safety governor: lowers render cost after sustained slow frames and recovers gradually. */\n  private updateAdaptiveGraphics(deltaSeconds: number): void {\n    if (this.graphicsProfile.platform !== 'desktop') return;\n    this.graphicsSampleElapsed += deltaSeconds;\n    if (this.graphicsSampleElapsed < 5) return;\n    this.graphicsSampleElapsed = 0;\n    const fps = this.engine.getFps();\n    if (fps > 0 && fps < 40) {\n      this.lowFpsWindows += 1;\n      this.stableFpsWindows = 0;\n    } else if (fps >= 55) {\n      this.stableFpsWindows += 1;\n      this.lowFpsWindows = 0;\n    } else {\n      this.lowFpsWindows = 0;\n      this.stableFpsWindows = 0;\n    }\n    if (this.lowFpsWindows >= 2 && this.lowFpsWindows % 2 === 0) {\n      const current = this.engine.getHardwareScalingLevel();\n      this.engine.setHardwareScalingLevel(Math.min(1.35, current + 0.12));\n    }\n    if (this.lowFpsWindows >= 4) {\n      if (this.pipeline) this.pipeline.bloomEnabled = false;\n      this.scene.fogEnabled = false;\n    }\n    if (this.stableFpsWindows >= 3) {\n      const baseline = this.graphicsProfile.hardwareScalingLevel ?? 1;\n      const current = this.engine.getHardwareScalingLevel();\n      if (current > baseline + 0.03) {\n        this.engine.setHardwareScalingLevel(Math.max(baseline, current - 0.06));\n      } else {\n        if (this.pipeline && this.graphicsProfile.bloomEnabled) this.pipeline.bloomEnabled = true;\n        this.scene.fogEnabled = this.graphicsProfile.fogDensity > 0;\n      }\n      this.stableFpsWindows = 0;\n    }\n  }\n\n  private castHeal(): void {"),
    ])

    patch_file(root, "src/world/WildhavenWorld.ts", [
        ("import type { CircleObstacle } from '../core/MovementMath';", "import type { CircleObstacle } from '../core/MovementMath';\nimport type { GraphicsProfile } from '../graphics/GraphicsProfile';"),
        ("export function createWildhavenWorld(scene: Scene): WildhavenWorld {", "export function createWildhavenWorld(scene: Scene, graphics?: Pick<GraphicsProfile, 'shadowMapSize' | 'shadowBlurKernel' | 'environmentDensity'>): WildhavenWorld {"),
        ("  const shadows = new ShadowGenerator(GAME_CONFIG.shadowMapSize, sun);\n  shadows.useBlurExponentialShadowMap = true;\n  shadows.blurKernel = 20;", "  const shadows = new ShadowGenerator(graphics?.shadowMapSize ?? GAME_CONFIG.shadowMapSize, sun);\n  shadows.useBlurExponentialShadowMap = true;\n  shadows.blurKernel = graphics?.shadowBlurKernel ?? 20;"),
        ("    [-25, 7, 1.15], [26, -18, 1.1], [27, 9, 1.2], [-27, -21, 1.15],\n  ];", "    [-25, 7, 1.15], [26, -18, 1.1], [27, 9, 1.2], [-27, -21, 1.15],\n  ];\n  if ((graphics?.environmentDensity ?? 0) >= 0.5) {\n    treeSpots.push([-31, -12, 0.88], [31, -4, 0.95], [8, 31, 0.88]);\n  }\n  if ((graphics?.environmentDensity ?? 0) >= 1) {\n    treeSpots.push([-30, 16, 0.92], [-8, 31, 0.82], [30, 20, 0.86]);\n  }\n  if ((graphics?.environmentDensity ?? 0) >= 2) {\n    treeSpots.push([-22, 30, 0.78], [22, 29, 0.82], [-33, 24, 0.76], [33, -23, 0.82]);\n  }"),
        ("diameterBottom: 0.56 * scale, tessellation: 6,", "diameterBottom: 0.56 * scale, tessellation: (graphics?.environmentDensity ?? 0) >= 2 ? 14 : (graphics?.environmentDensity ?? 0) >= 1 ? 10 : (graphics?.environmentDensity ?? 0) >= 0.5 ? 8 : 6,"),
        ("diameter: 2.5 * scale, segments: 5,", "diameter: 2.5 * scale, segments: (graphics?.environmentDensity ?? 0) >= 2 ? 12 : (graphics?.environmentDensity ?? 0) >= 1 ? 9 : (graphics?.environmentDensity ?? 0) >= 0.5 ? 7 : 5,"),
        ("    [23, 2, 1.15], [-24, 22, 1.3], [5, 29, 1.05],\n  ];", "    [23, 2, 1.15], [-24, 22, 1.3], [5, 29, 1.05],\n  ];\n  if ((graphics?.environmentDensity ?? 0) >= 0.5) rockSpots.push([-31, 0, 0.9], [31, 12, 0.95]);\n  if ((graphics?.environmentDensity ?? 0) >= 1) rockSpots.push([1, 33, 0.82]);"),
        ("  for (let i = 0; i < 18; i += 1) {", "  const flowerCount = (graphics?.environmentDensity ?? 0) >= 2 ? 52 : (graphics?.environmentDensity ?? 0) >= 1 ? 36 : (graphics?.environmentDensity ?? 0) >= 0.5 ? 26 : 18;\n  for (let i = 0; i < flowerCount; i += 1) {"),
        ("{ diameter: 0.22, segments: 5 }", "{ diameter: 0.22, segments: (graphics?.environmentDensity ?? 0) >= 1 ? 8 : 5 }"),
    ])

    html_change = [
        ('        <div class="hud-right">\n          <div id="fps-readout" class="hud-chip">FPS: --</div>\n          <button id="pause-button" class="hud-button" type="button" aria-label="Oyunu duraklat">Ⅱ</button>\n        </div>',
         '        <div class="hud-right">\n          <div id="graphics-profile-readout" class="hud-chip graphics-profile-chip">CİHAZ ALGILANIYOR</div>\n          <div id="fps-readout" class="hud-chip">FPS: --</div>\n          <button id="graphics-settings-button" class="hud-button" type="button" aria-label="Grafik ayarları" aria-expanded="false" aria-controls="graphics-settings-panel">⚙</button>\n          <button id="pause-button" class="hud-button" type="button" aria-label="Oyunu duraklat">Ⅱ</button>\n        </div>'),
        ('      <div id="portrait-notice">',
         '      <section id="graphics-settings-panel" class="graphics-settings hidden" role="dialog" aria-label="Grafik profili seçimi">\n        <div class="graphics-settings-card">\n          <div class="graphics-kicker">WILDHAVEN · GÖRÜNTÜ</div>\n          <h2>Grafik profili</h2>\n          <p id="graphics-device-description">Cihaz özellikleri algılanıyor.</p>\n          <div id="graphics-mode-options" class="graphics-mode-options">\n            <button type="button" data-graphics-mode="auto" aria-pressed="true">OTOMATİK</button>\n            <button type="button" data-graphics-mode="mobile" aria-pressed="false">TELEFON</button>\n            <button type="button" data-graphics-mode="desktop" aria-pressed="false">BİLGİSAYAR</button>\n          </div>\n          <div class="graphics-settings-note">Otomatik mod cihazını tanır. Değişiklikler oyunu yeniden başlatır; kayıtlı ilerlemen korunur.</div>\n          <button id="graphics-settings-close" class="graphics-close-button" type="button">KAPAT</button>\n        </div>\n      </section>\n\n      <div id="portrait-notice">'),
    ]
    patch_file(root, "index.html", html_change)

    css = r'''
/* Device-aware presentation: mobile controls remain unchanged; desktop uses keyboard and mouse. */
.graphics-profile-chip { color: #d8eddf; border-color: rgba(151, 211, 177, .3); }
#graphics-settings-button { font-size: 18px; }
.graphics-settings { position: absolute; z-index: 12; top: max(62px, calc(env(safe-area-inset-top) + 54px)); right: max(14px, env(safe-area-inset-right)); width: min(340px, calc(100vw - 28px)); pointer-events: auto; }
.graphics-settings-card { padding: 18px; border: 1px solid rgba(190, 226, 218, .28); border-radius: 16px; background: rgba(8, 22, 24, .94); box-shadow: 0 18px 48px rgba(0,0,0,.38); backdrop-filter: blur(16px); }
.graphics-kicker { color: #e0bd72; font-size: 8px; font-weight: 900; letter-spacing: .22em; }
.graphics-settings-card h2 { margin: 8px 0 5px; font-family: Georgia, serif; font-size: 22px; font-weight: 500; }
.graphics-settings-card p { margin: 0 0 13px; color: #c1d0c8; font-size: 11px; line-height: 1.5; }
.graphics-mode-options { display: grid; grid-template-columns: 1fr; gap: 7px; }
.graphics-mode-options button, .graphics-close-button { min-height: 36px; padding: 0 12px; border: 1px solid rgba(190, 226, 218, .25); border-radius: 9px; background: rgba(255,255,255,.045); color: #e5eee8; font-size: 9px; font-weight: 900; letter-spacing: .12em; text-align: left; cursor: pointer; }
.graphics-mode-options button[aria-pressed="true"] { border-color: rgba(224,189,114,.75); background: rgba(224,189,114,.14); color: #f1dcae; }
.graphics-settings-note { margin: 11px 0; color: #9eafa5; font-size: 9px; line-height: 1.45; }
.graphics-close-button { width: 100%; min-height: 32px; text-align: center; background: rgba(255,255,255,.08); }
html[data-wildhaven-device="mobile"] .graphics-profile-chip { display: none; }
html[data-wildhaven-device="desktop"] #joystick-base,
html[data-wildhaven-device="desktop"] #sprint-button { display: none; }
@media (min-width: 900px) {
  .party-panel { width: 300px; padding: 12px 14px; }
  .target-panel { width: 260px; padding: 11px 13px; }
  .party-heading, .target-heading { font-size: 9px; }
  .party-info strong, .hp-value { font-size: 9px; }
  .companion-line { font-size: 8px; }
  .target-heading span:last-child, .target-hp-value { font-size: 8px; }
  #status-readout { max-width: 48vw; font-size: 11px; }
}
@media (max-width: 600px) {
  .graphics-profile-chip { display: none; }
  .graphics-settings { top: max(58px, calc(env(safe-area-inset-top) + 50px)); }
}
'''
    style_path = root / "src/styles.css"
    style_path.write_text(style_path.read_text(encoding="utf-8") + "\n" + css, encoding="utf-8")

    tests = r'''import test from 'node:test';
import assert from 'node:assert/strict';
import { resolveGraphicsProfile } from '../src/graphics/GraphicsProfile.ts';

const desktopProbe = {
  userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36',
  userAgentMobile: false, coarsePointer: false, minViewportDimension: 768,
  cpuCores: 6, deviceMemoryGb: 8, maxTextureSize: 8192,
};

test('automatic phone profile preserves Foundation 0.8 rendering defaults', () => {
  const p = resolveGraphicsProfile('auto', {
    userAgent: 'Mozilla/5.0 (Linux; Android 15; Mobile) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36',
    userAgentMobile: true, coarsePointer: true, minViewportDimension: 360,
    cpuCores: 8, deviceMemoryGb: 8, maxTextureSize: 8192,
  });
  assert.equal(p.platform, 'mobile'); assert.equal(p.tier, 'mobile');
  assert.equal(p.shadowMapSize, 1024); assert.equal(p.hardwareScalingLevel, null);
  assert.equal(p.renderDistance, null); assert.equal(p.fogDensity, 0);
  assert.equal(p.fxaaEnabled, false); assert.equal(p.bloomEnabled, false);
  assert.equal(p.environmentDensity, 0);
});

test('small touch devices are recognized even if the browser hides its mobile user agent', () => {
  const p = resolveGraphicsProfile('auto', {
    userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36',
    userAgentMobile: false, coarsePointer: true, minViewportDimension: 412,
    cpuCores: 4, deviceMemoryGb: 4, maxTextureSize: 4096,
  });
  assert.equal(p.platform, 'mobile');
});

test('average PC receives longer view distance, higher-resolution shadows and denser foliage', () => {
  const p = resolveGraphicsProfile('auto', desktopProbe);
  assert.equal(p.platform, 'desktop'); assert.equal(p.tier, 'balanced');
  assert.equal(p.shadowMapSize, 2048); assert.ok(p.renderDistance > 100);
  assert.ok(p.cameraRadius > 11.5); assert.equal(p.fxaaEnabled, true);
  assert.equal(p.bloomEnabled, false); assert.equal(p.environmentDensity, 1);
});

test('strong PC receives bloom and the full quality preset', () => {
  const p = resolveGraphicsProfile('auto', { ...desktopProbe, cpuCores: 12, deviceMemoryGb: 16 });
  assert.equal(p.tier, 'quality'); assert.equal(p.bloomEnabled, true);
  assert.equal(p.fxaaEnabled, true); assert.equal(p.environmentDensity, 2);
  assert.ok(p.hardwareScalingLevel < 1);
});

test('low-end PC does not require gaming hardware', () => {
  const p = resolveGraphicsProfile('auto', { ...desktopProbe, cpuCores: 2, deviceMemoryGb: 2, maxTextureSize: 4096 });
  assert.equal(p.tier, 'performance'); assert.equal(p.shadowMapSize, 1024);
  assert.equal(p.bloomEnabled, false); assert.equal(p.fxaaEnabled, false);
  assert.ok(p.renderDistance > 100);
});

test('players can override automatic platform detection', () => {
  const mobile = resolveGraphicsProfile('mobile', desktopProbe);
  const desktop = resolveGraphicsProfile('desktop', {
    ...desktopProbe, userAgentMobile: true, coarsePointer: true, minViewportDimension: 390,
  });
  assert.equal(mobile.platform, 'mobile'); assert.equal(desktop.platform, 'desktop');
  assert.equal(desktop.tier, 'balanced');
});
'''
    (root / "tests/graphics-profile.test.mjs").write_text(tests, encoding="utf-8")
    print("Applied PC/mobile graphics profiles and six focused graphics tests.")

if __name__ == "__main__":
    main()
