import {
  Color3,
  DirectionalLight,
  HemisphericLight,
  Mesh,
  MeshBuilder,
  Scene,
  ShadowGenerator,
  StandardMaterial,
  Vector3,
} from '@babylonjs/core';
import { LoadAssetContainerAsync } from '@babylonjs/core/Loading/sceneLoader';
import { GAME_CONFIG } from '../core/GameConfig';
import type { CircleObstacle } from '../core/MovementMath';

const ENVIRONMENT_URL = 'assets/world/emerald_meadows_environment_v1.glb';
const MANIFEST_URL = 'assets/world/wildhaven_art_v1_manifest.json';

interface CollisionCircle {
  x: number;
  z: number;
  radius: number;
  kind?: string;
}

interface ArtManifest {
  status?: string;
  collision_circles?: CollisionCircle[];
}

type LoadedContainer = Awaited<ReturnType<typeof LoadAssetContainerAsync>>;

export interface WildhavenWorld {
  obstacles: CircleObstacle[];
  shadows: ShadowGenerator;
  /** Resolves when the generated environment has replaced the temporary fallback. */
  ready: Promise<void>;
  dispose: () => void;
}

/**
 * Builds a safe temporary meadow first, then swaps in the Blender-authored GLB.
 * Movement code keeps using the same obstacle array, so collision data updates atomically.
 */
export function createWildhavenWorld(scene: Scene): WildhavenWorld {
  const ambient = new HemisphericLight('wildhaven-ambient', new Vector3(0, 1, 0), scene);
  ambient.intensity = 0.76;
  ambient.groundColor = new Color3(0.25, 0.29, 0.21);

  const sun = new DirectionalLight('wildhaven-sun', new Vector3(-0.42, -1, -0.32), scene);
  sun.position = new Vector3(18, 28, 14);
  sun.intensity = 1.25;

  const shadows = new ShadowGenerator(GAME_CONFIG.shadowMapSize, sun);
  shadows.useBlurExponentialShadowMap = true;
  shadows.blurKernel = 20;
  shadows.setDarkness(0.22);

  const fallbackMaterials: StandardMaterial[] = [];
  const fallbackMeshes: Mesh[] = [];
  const makeMaterial = (name: string, color: Color3): StandardMaterial => {
    const result = material(scene, name, color);
    fallbackMaterials.push(result);
    return result;
  };

  const grass = makeMaterial('meadow-grass-fallback', new Color3(0.25, 0.43, 0.25));
  const path = makeMaterial('meadow-path-fallback', new Color3(0.48, 0.40, 0.27));
  const trunk = makeMaterial('tree-trunk-fallback', new Color3(0.31, 0.22, 0.15));
  const leaves = makeMaterial('tree-leaves-fallback', new Color3(0.16, 0.34, 0.20));
  const rock = makeMaterial('meadow-rock-fallback', new Color3(0.39, 0.42, 0.37));
  const flower = makeMaterial('meadow-flower-fallback', new Color3(0.86, 0.69, 0.37));

  const addFallbackMesh = (mesh: Mesh): Mesh => {
    fallbackMeshes.push(mesh);
    return mesh;
  };

  const ground = addFallbackMesh(MeshBuilder.CreateGround('wildhaven-ground-fallback', {
    width: 80, height: 80, subdivisions: 2,
  }, scene));
  ground.material = grass;
  ground.receiveShadows = true;

  const trail = addFallbackMesh(MeshBuilder.CreateGround('wildhaven-trail-fallback', {
    width: 5.5, height: 80, subdivisions: 1,
  }, scene));
  trail.position.y = 0.012;
  trail.material = path;
  trail.receiveShadows = true;

  const obstacles: CircleObstacle[] = [];
  const treeSpots: Array<[number, number, number]> = [
    [-12, -10, 1.1], [-17, -2, 1.15], [-12, 9, 1.0], [-18, 18, 1.2],
    [12, -13, 1.15], [18, -7, 1.0], [13, 8, 1.15], [19, 17, 1.2],
    [-25, 7, 1.15], [26, -18, 1.1], [27, 9, 1.2], [-27, -21, 1.15],
  ];

  treeSpots.forEach(([x, z, scale], index) => {
    const treeTrunk = addFallbackMesh(MeshBuilder.CreateCylinder(`tree-trunk-${index}`, {
      height: 2.7 * scale, diameterTop: 0.34 * scale, diameterBottom: 0.56 * scale, tessellation: 6,
    }, scene));
    treeTrunk.position = new Vector3(x, 1.35 * scale, z);
    treeTrunk.material = trunk;
    shadows.addShadowCaster(treeTrunk);

    const crown = addFallbackMesh(MeshBuilder.CreateSphere(`tree-crown-${index}`, {
      diameter: 2.5 * scale, segments: 5,
    }, scene));
    crown.position = new Vector3(x, 3.0 * scale, z);
    crown.scaling = new Vector3(1, 0.82, 1);
    crown.material = leaves;
    shadows.addShadowCaster(crown);
    obstacles.push({ x, z, radius: 0.72 * scale });
  });

  const rockSpots: Array<[number, number, number]> = [
    [-8, -19, 1.25], [9, -22, 1.1], [10, 20, 1.35], [-21, -14, 1.2],
    [23, 2, 1.15], [-24, 22, 1.3], [5, 29, 1.05],
  ];

  rockSpots.forEach(([x, z, scale], index) => {
    const mesh = addFallbackMesh(MeshBuilder.CreateBox(`meadow-rock-${index}`, {
      width: 1.25 * scale, height: 0.95 * scale, depth: 1.1 * scale,
    }, scene));
    mesh.position = new Vector3(x, 0.42 * scale, z);
    mesh.rotation.y = index * 0.63;
    mesh.rotation.x = 0.08 * (index % 3);
    mesh.material = rock;
    shadows.addShadowCaster(mesh);
    obstacles.push({ x, z, radius: 0.82 * scale });
  });

  for (let i = 0; i < 18; i += 1) {
    const x = ((i * 13) % 31) - 15.5;
    const z = ((i * 17) % 37) - 18.5;
    if (Math.abs(x) < 4.2 || obstacles.some((item) => Math.hypot(item.x - x, item.z - z) < item.radius + 2)) continue;
    const bloom = addFallbackMesh(MeshBuilder.CreateSphere(`meadow-bloom-${i}`, { diameter: 0.22, segments: 5 }, scene));
    bloom.position = new Vector3(x, 0.2, z);
    bloom.material = flower;
  }

  let disposed = false;
  let artContainer: LoadedContainer | null = null;

  const disposeFallback = (): void => {
    for (const mesh of fallbackMeshes) {
      shadows.removeShadowCaster(mesh);
      mesh.dispose(false, false);
    }
    for (const fallbackMaterial of fallbackMaterials) fallbackMaterial.dispose();
    fallbackMeshes.length = 0;
    fallbackMaterials.length = 0;
  };

  const ready = loadGeneratedEnvironment().catch((error: unknown) => {
    // The fallback remains playable when an asset is missing or malformed.
    console.warn('[WILDHAVEN] Generated environment could not be loaded; using fallback meadow.', error);
  });

  async function loadGeneratedEnvironment(): Promise<void> {
    const [container, response] = await Promise.all([
      LoadAssetContainerAsync(ENVIRONMENT_URL, scene),
      fetch(MANIFEST_URL),
    ]);

    if (!response.ok) {
      container.dispose();
      throw new Error(`Art manifest request failed: HTTP ${response.status}`);
    }

    const manifest = await response.json() as ArtManifest;
    const collisionData = manifest.collision_circles;
    if (manifest.status !== 'created' || !Array.isArray(collisionData) || collisionData.length === 0) {
      container.dispose();
      throw new Error('Art manifest is incomplete or has no generated collision circles.');
    }

    const generatedObstacles = collisionData.map((item, index): CircleObstacle => {
      if (
        !Number.isFinite(item.x) || !Number.isFinite(item.z) ||
        !Number.isFinite(item.radius) || item.radius <= 0
      ) {
        throw new Error(`Invalid generated collision circle at index ${index}`);
      }
      // Babylon's default glTF conversion mirrors local X when importing this Y-up asset.
      return { x: -item.x, z: item.z, radius: item.radius };
    });

    if (disposed) {
      container.dispose();
      return;
    }

    container.addAllToScene();
    for (const mesh of container.meshes) {
      mesh.isPickable = false;
      mesh.receiveShadows = true;
      if (/Tree|Shrub|Stones|Observatory|Crystal/.test(mesh.name)) {
        shadows.addShadowCaster(mesh);
      }
    }

    obstacles.splice(0, obstacles.length, ...generatedObstacles);
    artContainer = container;
    disposeFallback();
    console.info(
      `[WILDHAVEN] Emerald Meadows loaded: ${container.meshes.length} mesh layers, ${generatedObstacles.length} collision circles.`,
    );
  }

  return {
    obstacles,
    shadows,
    ready,
    dispose: () => {
      if (disposed) return;
      disposed = true;
      if (artContainer) {
        artContainer.removeAllFromScene();
        artContainer.dispose();
        artContainer = null;
      }
      disposeFallback();
      shadows.dispose();
      ambient.dispose();
      sun.dispose();
    },
  };
}

function material(scene: Scene, name: string, color: Color3): StandardMaterial {
  const result = new StandardMaterial(name, scene);
  result.diffuseColor = color;
  result.specularColor = new Color3(0.06, 0.06, 0.06);
  return result;
}
