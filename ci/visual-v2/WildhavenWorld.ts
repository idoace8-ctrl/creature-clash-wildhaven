import {
  Color3,
  DirectionalLight,
  HemisphericLight,
  Mesh,
  MeshBuilder,
  ParticleSystem,
  PBRMaterial,
  Scene,
  ShadowGenerator,
  StandardMaterial,
  Texture,
  Vector3,
} from '@babylonjs/core';
import { LoadAssetContainerAsync } from '@babylonjs/core/Loading/sceneLoader';
import { GAME_CONFIG } from '../core/GameConfig';
import type { CircleObstacle } from '../core/MovementMath';

const ENVIRONMENT_URL = 'assets/world/emerald_meadows_environment_v2.glb';
const MANIFEST_URL = 'assets/world/wildhaven_art_v2_manifest.json';

interface CollisionCircle {
  x: number;
  z: number;
  radius: number;
  kind?: string;
}

interface HeightMap {
  width: number;
  depth: number;
  min_x: number;
  min_z: number;
  step: number;
  values: number[][];
}

interface ArtManifest {
  status?: string;
  collision_circles?: CollisionCircle[];
  height_map?: HeightMap;
}

type LoadedContainer = Awaited<ReturnType<typeof LoadAssetContainerAsync>>;

export interface WildhavenWorld {
  obstacles: CircleObstacle[];
  shadows: ShadowGenerator;
  ready: Promise<void>;
  getGroundHeight: (worldX: number, worldZ: number) => number;
  dispose: () => void;
}

/**
 * Foundation 0.8 Visual V2 world:
 * - Keeps a safe, low-cost fallback while Blender GLB and manifest load.
 * - Loads generated art atomically.
 * - Uses the same height map for player, companion and sentinel grounding.
 * - Converts authored Blender X coordinates to Babylon's imported handedness.
 */
export function createWildhavenWorld(scene: Scene): WildhavenWorld {
  const ambient = new HemisphericLight('wildhaven-v2-ambient', new Vector3(0, 1, 0), scene);
  ambient.intensity = 1.18;
  ambient.groundColor = new Color3(0.34, 0.42, 0.32);

  const sun = new DirectionalLight('wildhaven-v2-sun', new Vector3(-0.42, -1, -0.32), scene);
  sun.position = new Vector3(18, 30, 14);
  sun.intensity = 1.82;

  const shadows = new ShadowGenerator(GAME_CONFIG.shadowMapSize, sun);
  shadows.useBlurExponentialShadowMap = true;
  shadows.blurKernel = 18;
  shadows.setDarkness(0.16);

  const fallbackMaterial = new StandardMaterial('wildhaven-v2-fallback-material', scene);
  fallbackMaterial.diffuseColor = new Color3(0.28, 0.43, 0.25);
  fallbackMaterial.specularColor = new Color3(0.04, 0.05, 0.04);

  const fallbackPathMaterial = new StandardMaterial('wildhaven-v2-fallback-path', scene);
  fallbackPathMaterial.diffuseColor = new Color3(0.50, 0.36, 0.23);
  fallbackPathMaterial.specularColor = new Color3(0.04, 0.04, 0.04);

  const fallbackMeshes: Mesh[] = [];
  let ambientMotes: ParticleSystem | null = null;
  let motesTexture: Texture | null = null;
  let waterAnimationObserver: ReturnType<typeof scene.onBeforeRenderObservable.add> | null = null;
  const ground = MeshBuilder.CreateGround('wildhaven-v2-fallback-ground', {
    width: 96, height: 96, subdivisions: 2,
  }, scene);
  ground.material = fallbackMaterial;
  ground.receiveShadows = true;
  fallbackMeshes.push(ground);

  const trail = MeshBuilder.CreateGround('wildhaven-v2-fallback-trail', {
    width: 4.5, height: 96, subdivisions: 1,
  }, scene);
  trail.position.y = 0.015;
  trail.material = fallbackPathMaterial;
  fallbackMeshes.push(trail);

  const obstacles: CircleObstacle[] = [];
  let heightMap: HeightMap | null = null;
  let artContainer: LoadedContainer | null = null;
  let disposed = false;

  const getGroundHeight = (worldX: number, worldZ: number): number => {
    const map = heightMap;
    if (!map) return 0;
    // The Babylon glTF importer mirrors authored local X in this project.
    const authoredX = -worldX;
    const gridX = clamp((authoredX - map.min_x) / map.step, 0, map.width - 1);
    const gridZ = clamp((worldZ - map.min_z) / map.step, 0, map.depth - 1);
    const x0 = Math.floor(gridX);
    const z0 = Math.floor(gridZ);
    const x1 = Math.min(map.width - 1, x0 + 1);
    const z1 = Math.min(map.depth - 1, z0 + 1);
    const tx = gridX - x0;
    const tz = gridZ - z0;
    const h00 = map.values[z0]?.[x0] ?? 0;
    const h10 = map.values[z0]?.[x1] ?? h00;
    const h01 = map.values[z1]?.[x0] ?? h00;
    const h11 = map.values[z1]?.[x1] ?? h01;
    const top = h00 + (h10 - h00) * tx;
    const bottom = h01 + (h11 - h01) * tx;
    return top + (bottom - top) * tz;
  };

  // Subtle meadow pollen/firefly motes: 48 pooled sprites, not per-frame mesh objects.
  try {
    const canvas = document.createElement('canvas');
    canvas.width = 32;
    canvas.height = 32;
    const context = canvas.getContext('2d');
    if (context) {
      const gradient = context.createRadialGradient(16, 16, 1, 16, 16, 15);
      gradient.addColorStop(0, 'rgba(255, 239, 178, 0.95)');
      gradient.addColorStop(0.28, 'rgba(190, 236, 194, 0.54)');
      gradient.addColorStop(1, 'rgba(190, 236, 194, 0)');
      context.fillStyle = gradient;
      context.fillRect(0, 0, 32, 32);
      motesTexture = new Texture(canvas.toDataURL('image/png'), scene, true, false, Texture.BILINEAR_SAMPLINGMODE);
      ambientMotes = new ParticleSystem('wildhaven-v2-meadow-pollen', 48, scene);
      ambientMotes.particleTexture = motesTexture;
      ambientMotes.emitter = Vector3.Zero();
      ambientMotes.createBoxEmitter(
        new Vector3(-0.06, 0.12, -0.06),
        new Vector3(0.06, 0.34, 0.06),
        new Vector3(-42, 0.35, -42),
        new Vector3(42, 4.6, 42),
      );
      ambientMotes.color1.set(1.0, 0.88, 0.58, 0.70);
      ambientMotes.color2.set(0.58, 0.92, 0.78, 0.48);
      ambientMotes.colorDead.set(0.62, 0.86, 0.72, 0);
      ambientMotes.minSize = 0.035;
      ambientMotes.maxSize = 0.095;
      ambientMotes.minLifeTime = 4.0;
      ambientMotes.maxLifeTime = 7.5;
      ambientMotes.emitRate = 12;
      ambientMotes.minEmitPower = 0.02;
      ambientMotes.maxEmitPower = 0.09;
      ambientMotes.minAngularSpeed = -0.6;
      ambientMotes.maxAngularSpeed = 0.6;
      ambientMotes.minEmitBox = new Vector3(-42, 0.35, -42);
      ambientMotes.maxEmitBox = new Vector3(42, 4.6, 42);
      ambientMotes.gravity = new Vector3(0, 0.018, 0);
      ambientMotes.updateSpeed = 0.012;
      ambientMotes.start();
    }
  } catch (error) {
    console.warn('[WILDHAVEN] Ambient V2 motes unavailable; continuing without them.', error);
  }

  const disposeFallback = (): void => {
    for (const mesh of fallbackMeshes) mesh.dispose(false, false);
    fallbackMeshes.length = 0;
    fallbackMaterial.dispose();
    fallbackPathMaterial.dispose();
  };

  const ready = loadGeneratedEnvironment().catch((error: unknown) => {
    console.warn('[WILDHAVEN] Visual V2 environment could not be loaded; fallback meadow remains active.', error);
  });

  async function loadGeneratedEnvironment(): Promise<void> {
    let container: LoadedContainer | null = null;
    try {
      const [loaded, response] = await Promise.all([
        LoadAssetContainerAsync(ENVIRONMENT_URL, scene),
        fetch(MANIFEST_URL),
      ]);
      container = loaded;
      if (!response.ok) throw new Error(`Art V2 manifest request failed: HTTP ${response.status}`);
      const manifest = await response.json() as ArtManifest;
      const collisions = manifest.collision_circles;
      const map = manifest.height_map;
      if (manifest.status !== 'created' || !Array.isArray(collisions) || collisions.length < 20) {
        throw new Error('Art V2 manifest is incomplete or collision data is missing.');
      }
      if (
        !map || map.width < 2 || map.depth < 2 || map.step <= 0 ||
        !Array.isArray(map.values) || map.values.length !== map.depth ||
        map.values.some((row) => !Array.isArray(row) || row.length !== map.width || row.some((value) => !Number.isFinite(value)))
      ) {
        throw new Error('Art V2 height map is missing or malformed.');
      }
      const generatedObstacles = collisions.map((item, index): CircleObstacle => {
        if (!Number.isFinite(item.x) || !Number.isFinite(item.z) ||
            !Number.isFinite(item.radius) || item.radius <= 0) {
          throw new Error(`Invalid Art V2 collision circle at index ${index}`);
        }
        return { x: -item.x, z: item.z, radius: item.radius };
      });

      if (disposed) {
        container.dispose();
        return;
      }

      container.addAllToScene();
      let riverAlbedo: Texture | null = null;
      for (const mesh of container.meshes) {
        if (mesh.getTotalVertices() === 0) continue;
        mesh.isPickable = false;
        mesh.receiveShadows = true;
        if (/Tree_Clusters|Observatory_Ruins|Stone_Bridge|Rock_Outcrops|River_Details/.test(mesh.name)) {
          shadows.addShadowCaster(mesh);
        }
        if (/Whispering_River/.test(mesh.name) && mesh.material instanceof PBRMaterial) {
          riverAlbedo = mesh.material.albedoTexture as Texture | null;
          mesh.material.roughness = 0.24;
          mesh.material.metallic = 0.035;
          if (riverAlbedo) {
            riverAlbedo.wrapU = Texture.WRAP_ADDRESSMODE;
            riverAlbedo.wrapV = Texture.WRAP_ADDRESSMODE;
          }
        }
      }
      if (riverAlbedo) {
        const texture = riverAlbedo;
        waterAnimationObserver = scene.onBeforeRenderObservable.add(() => {
          const delta = Math.min(scene.getEngine().getDeltaTime() / 1000, 0.05);
          texture.vOffset = (texture.vOffset + delta * 0.012) % 1;
        });
      }

      heightMap = map;
      obstacles.splice(0, obstacles.length, ...generatedObstacles);
      artContainer = container;
      container = null;
      disposeFallback();
      console.info(
        `[WILDHAVEN] Emerald Meadows V2 loaded: ${artContainer.meshes.length} mesh layers, ${generatedObstacles.length} collision circles, ${map.width}×${map.depth} height map.`,
      );
    } catch (error) {
      if (container) {
        container.removeAllFromScene();
        container.dispose();
      }
      throw error;
    }
  }

  return {
    obstacles,
    shadows,
    ready,
    getGroundHeight,
    dispose: () => {
      if (disposed) return;
      disposed = true;
      if (artContainer) {
        artContainer.removeAllFromScene();
        artContainer.dispose();
        artContainer = null;
      }
      disposeFallback();
      ambientMotes?.stop();
      ambientMotes?.dispose();
      ambientMotes = null;
      if (waterAnimationObserver) {
        scene.onBeforeRenderObservable.remove(waterAnimationObserver);
        waterAnimationObserver = null;
      }
      motesTexture?.dispose();
      motesTexture = null;
      obstacles.length = 0;
      shadows.dispose();
      ambient.dispose();
      sun.dispose();
    },
  };
}

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}
