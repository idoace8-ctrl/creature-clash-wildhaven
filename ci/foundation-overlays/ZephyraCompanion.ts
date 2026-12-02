import { AnimationGroup, Scene, TransformNode, Vector3 } from '@babylonjs/core';
import { LoadAssetContainerAsync } from '@babylonjs/core/Loading/sceneLoader';
import {
  calculateEscortTarget,
  importedLocalPointToWorld,
  smoothFollowPosition,
  worldPointToImportedLocal,
  worldYawToImportedLocal,
} from './CompanionFollowMath';

const ASSET_URL = 'assets/creatures/zephyra/zephyra_blockout.glb';
const CLIP_SECONDS: Record<string, number> = {
  Glide: 1.2,
  Bond: 1.9,
};

type LoadedContainer = Awaited<ReturnType<typeof LoadAssetContainerAsync>>;
type VfxName = 'wind' | 'bond';

interface VfxEffect {
  name: VfxName;
  root: TransformNode;
  container: LoadedContainer;
  durationSeconds: number;
  elapsedSeconds: number;
}

/**
 * Loads the first Zephyra GLB and runs a deliberately simple escort behaviour.
 * This is an asset/animation integration test, not the final companion AI.
 */
export class ZephyraCompanion {
  private readonly container: LoadedContainer;
  private readonly root: TransformNode;
  private readonly clips = new Map<string, AnimationGroup>();
  private readonly effects = new Map<VfxName, VfxEffect>();
  private activeEffect: VfxEffect | null = null;
  private pendingEffect: VfxName | null = null;
  private currentClip: AnimationGroup | null = null;
  private overrideClip = false;
  private overrideRemaining = 0;
  private disposed = false;

  private constructor(
    scene: Scene,
    container: LoadedContainer,
    root: TransformNode,
    animationGroups: AnimationGroup[],
  ) {
    this.container = container;
    this.root = root;
    for (const group of animationGroups) this.clips.set(group.name, group);
    this.playLoop('Idle', 1);
    void this.loadVfx(scene);
  }

  static async load(scene: Scene): Promise<ZephyraCompanion> {
    const container = await LoadAssetContainerAsync(ASSET_URL, scene);
    container.addAllToScene();

    // Babylon's glTF loader may insert a common '__root__' node above authored glTF nodes.
    // Search the full TransformNode collection instead of assuming the authored root is a scene root.
    const rootNode = container.transformNodes.find((node) => node.name === 'Zephyra_Rig');
    if (!rootNode) {
      container.removeAllFromScene();
      container.dispose();
      throw new Error('Zephyra GLB içinde Zephyra_Rig TransformNode bulunamadı.');
    }

    // The authored root has no base rotation; use Euler yaw for follow-facing.
    // GLTF loaders may materialize an identity quaternion, which would otherwise override rotation.y.
    rootNode.rotationQuaternion = null;
    const companion = new ZephyraCompanion(scene, container, rootNode, container.animationGroups ?? []);
    // Babylon's default LH conversion reflects the imported asset's local X axis.
    // Convert intended world X/yaw into the authored GLB node's local coordinates.
    const initialLocal = worldPointToImportedLocal({ x: -1.8, z: -2.7 });
    companion.root.position.x = initialLocal.x;
    companion.root.position.y = 0.05; // preserve the GLB's ground-contact offset
    companion.root.position.z = initialLocal.z;
    return companion;
  }

  update(deltaSeconds: number, playerX: number, playerZ: number, playerYaw: number): void {
    if (this.disposed) return;
    this.updateEffect(deltaSeconds);

    if (this.overrideClip) {
      this.overrideRemaining -= deltaSeconds;
      if (this.overrideRemaining <= 0) {
        this.overrideClip = false;
      } else {
        return;
      }
    }

    // Desired position is left and slightly behind the player, in player-local space.
    const target = calculateEscortTarget(playerX, playerZ, playerYaw);
    const currentWorld = importedLocalPointToWorld({
      x: this.root.position.x,
      z: this.root.position.z,
    });
    const dx = target.x - currentWorld.x;
    const dz = target.z - currentWorld.z;
    const distance = Math.hypot(dx, dz);
    const next = smoothFollowPosition(currentWorld, target, deltaSeconds);

    // The Babylon __root__ handedness conversion mirrors local X; keep that mapping explicit.
    const importedLocal = worldPointToImportedLocal(next);
    this.root.position.x = importedLocal.x;
    this.root.position.z = importedLocal.z;

    if (distance > 0.22) this.root.rotation.y = worldYawToImportedLocal(Math.atan2(dx, dz));

    if (distance > 3.4) {
      this.playLoop('Sprint', 1.08);
    } else if (distance > 0.65) {
      this.playLoop('Walk', 1);
    } else {
      this.playLoop('Idle', 1);
    }
  }

  playGlide(): void {
    this.playOnce('Glide');
    this.showEffect('wind');
  }

  playBond(): void {
    this.playOnce('Bond');
    this.showEffect('bond');
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    for (const group of this.clips.values()) group.stop();
    for (const effect of this.effects.values()) {
      effect.root.setEnabled(false);
      for (const node of effect.container.rootNodes) node.parent = null;
      effect.root.dispose(false, false);
      effect.container.removeAllFromScene();
      effect.container.dispose();
    }
    this.effects.clear();
    this.activeEffect = null;
    this.container.removeAllFromScene();
    this.container.dispose();
  }

  private async loadVfx(scene: Scene): Promise<void> {
    const sources: Array<{ name: VfxName; url: string; durationSeconds: number }> = [
      { name: 'wind', url: 'assets/world/wind_glide_vfx_v1.glb', durationSeconds: 1.2 },
      { name: 'bond', url: 'assets/world/bond_vfx_v1.glb', durationSeconds: 1.9 },
    ];

    await Promise.all(sources.map(async (source) => {
      let container: LoadedContainer | null = null;
      let effectRoot: TransformNode | null = null;
      try {
        container = await LoadAssetContainerAsync(source.url, scene);
        if (this.disposed) {
          container.dispose();
          return;
        }
        container.addAllToScene();
        effectRoot = new TransformNode(`Zephyra_${source.name}_Vfx_Root`, scene);
        effectRoot.parent = this.root;
        effectRoot.setEnabled(false);
        for (const node of container.rootNodes) node.parent = effectRoot;
        this.effects.set(source.name, {
          name: source.name,
          root: effectRoot,
          container,
          durationSeconds: source.durationSeconds,
          elapsedSeconds: 0,
        });
        console.info(`[WILDHAVEN] Zephyra ${source.name} VFX loaded.`);
        if (this.pendingEffect === source.name) {
          this.pendingEffect = null;
          this.showEffect(source.name);
        }
      } catch (error) {
        if (effectRoot) {
          for (const node of container?.rootNodes ?? []) node.parent = null;
          effectRoot.dispose(false, false);
        }
        if (container) {
          container.removeAllFromScene();
          container.dispose();
        }
        console.warn(`[WILDHAVEN] Zephyra ${source.name} VFX could not be loaded.`, error);
      }
    }));
  }

  private showEffect(name: VfxName): void {
    if (this.activeEffect) this.activeEffect.root.setEnabled(false);
    const effect = this.effects.get(name);
    if (!effect) {
      this.pendingEffect = name;
      return;
    }
    effect.elapsedSeconds = 0;
    effect.root.rotation = new Vector3(0, 0, 0);
    effect.root.scaling = new Vector3(1, 1, 1);
    effect.root.setEnabled(true);
    this.activeEffect = effect;
    console.info(`[WILDHAVEN] Zephyra ${name} VFX activated.`);
  }

  private updateEffect(deltaSeconds: number): void {
    const effect = this.activeEffect;
    if (!effect) return;
    effect.elapsedSeconds += deltaSeconds;
    effect.root.rotation.y += deltaSeconds * (effect.name === 'wind' ? 2.1 : 0.85);
    const pulse = effect.name === 'bond'
      ? 0.94 + Math.sin(effect.elapsedSeconds * 8) * 0.06
      : 0.96 + Math.sin(effect.elapsedSeconds * 10) * 0.04;
    effect.root.scaling = new Vector3(pulse, pulse, pulse);
    if (effect.elapsedSeconds >= effect.durationSeconds) {
      effect.root.setEnabled(false);
      effect.root.rotation = new Vector3(0, 0, 0);
      effect.root.scaling = new Vector3(1, 1, 1);
      this.activeEffect = null;
    }
  }

  private playLoop(name: string, speedRatio: number): void {
    if (this.overrideClip) return;
    const next = this.clips.get(name);
    if (!next || next === this.currentClip) return;
    this.currentClip?.stop();
    this.currentClip = next;
    next.start(true, speedRatio);
  }

  private playOnce(name: string): void {
    const next = this.clips.get(name);
    if (!next) return;
    this.currentClip?.stop();
    this.currentClip = next;
    this.overrideClip = true;
    this.overrideRemaining = CLIP_SECONDS[name] ?? 1.5;
    next.start(false, 1);
  }
}
