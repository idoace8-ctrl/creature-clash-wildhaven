import { AnimationGroup, Scene, TransformNode } from '@babylonjs/core';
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

/**
 * Loads the first Zephyra GLB and runs a deliberately simple escort behaviour.
 * This is an asset/animation integration test, not the final companion AI.
 */
type LoadedContainer = Awaited<ReturnType<typeof LoadAssetContainerAsync>>;

export class ZephyraCompanion {
  private readonly container: LoadedContainer;
  private readonly root: TransformNode;
  private readonly clips = new Map<string, AnimationGroup>();
  private currentClip: AnimationGroup | null = null;
  private overrideClip = false;
  private overrideRemaining = 0;
  private disposed = false;

  private constructor(container: LoadedContainer, root: TransformNode, animationGroups: AnimationGroup[]) {
    this.container = container;
    this.root = root;
    for (const group of animationGroups) this.clips.set(group.name, group);
    this.playLoop('Idle', 1);
  }

  static async load(scene: Scene): Promise<ZephyraCompanion> {
    const container = await LoadAssetContainerAsync(ASSET_URL, scene);
    container.addAllToScene();

    // Babylon's glTF loader may insert a common '__root__' node above authored glTF nodes.
    // Search the full TransformNode collection instead of assuming the authored root is a scene root.
    const rootNode = container.transformNodes.find((node) => node.name === 'Zephyra_Root');
    if (!rootNode) {
      container.removeAllFromScene();
      container.dispose();
      throw new Error('Zephyra GLB içinde Zephyra_Root TransformNode bulunamadı.');
    }

    // The authored root has no base rotation; use Euler yaw for follow-facing.
    // GLTF loaders may materialize an identity quaternion, which would otherwise override rotation.y.
    rootNode.rotationQuaternion = null;
    const companion = new ZephyraCompanion(container, rootNode, container.animationGroups ?? []);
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
  }

  playBond(): void {
    this.playOnce('Bond');
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    for (const group of this.clips.values()) group.stop();
    this.container.removeAllFromScene();
    this.container.dispose();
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
