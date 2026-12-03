import { LoadAssetContainerAsync } from '@babylonjs/core/Loading/sceneLoader';
import { Material, Scene, TransformNode, Vector3 } from '@babylonjs/core';

type VfxKind = 'wind' | 'bond' | 'water';
type LoadedContainer = Awaited<ReturnType<typeof LoadAssetContainerAsync>>;

interface EffectKit {
  kind: VfxKind;
  container: LoadedContainer;
  root: TransformNode;
  materials: Array<{ material: Material; alpha: number }>;
  elapsed: number;
  duration: number;
  yaw: number;
  scale: number;
}

/**
 * Plays the static Blender-authored V2 mesh kits as short, pooled effects.
 * Mesh kits remain disabled while idle; no per-frame mesh creation is used.
 */
export class WildhavenV2Effects {
  private readonly kits = new Map<VfxKind, EffectKit>();
  private disposed = false;

  constructor(private readonly scene: Scene) {
    void this.load('wind', 'assets/world/wind_vfx_kit_v2.glb');
    void this.load('bond', 'assets/world/bond_vfx_kit_v2.glb');
    void this.load('water', 'assets/world/water_vfx_kit_v2.glb');
  }

  playWind(position: Vector3, yaw = 0): void {
    this.activate('wind', new Vector3(position.x, position.y + 0.45, position.z), yaw, 1.05, 0.85);
  }

  playBond(position: Vector3): void {
    this.activate('bond', new Vector3(position.x, position.y + 0.04, position.z), 0, 1.45, 0.88);
  }

  playWater(position: Vector3): void {
    this.activate('water', new Vector3(position.x, position.y + 0.08, position.z), 0, 1.15, 0.82);
  }

  update(deltaSeconds: number): void {
    if (this.disposed) return;
    const delta = Math.min(Math.max(deltaSeconds, 0), 0.05);
    for (const kit of this.kits.values()) {
      if (kit.elapsed < 0) continue;
      kit.elapsed += delta;
      const progress = Math.min(1, kit.elapsed / kit.duration);
      const eased = progress * progress * (3 - 2 * progress);
      const grow = kit.kind === 'bond' ? 0.84 + eased * 0.46 : 0.72 + eased * 0.62;
      kit.root.scaling.setAll(kit.scale * grow);
      kit.root.rotation.y = kit.yaw + delta * (kit.kind === 'wind' ? 1.8 : 0.7);
      kit.root.position.y += Math.sin(progress * Math.PI) * delta * (kit.kind === 'water' ? 0.10 : 0.16);
      for (const entry of kit.materials) entry.material.alpha = entry.alpha * (1 - progress * 0.72);
      if (progress >= 1) {
        kit.root.setEnabled(false);
        for (const entry of kit.materials) entry.material.alpha = entry.alpha;
        kit.elapsed = -1;
      }
    }
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    for (const kit of this.kits.values()) {
      kit.root.setEnabled(false);
      kit.root.dispose(false, true);
      kit.container.removeAllFromScene();
      kit.container.dispose();
    }
    this.kits.clear();
  }

  private async load(kind: VfxKind, url: string): Promise<void> {
    try {
      const container = await LoadAssetContainerAsync(url, this.scene);
      if (this.disposed) {
        container.dispose();
        return;
      }
      container.addAllToScene();
      const root = new TransformNode(`wildhaven-v2-${kind}-effect-root`, this.scene);
      for (const node of container.rootNodes) node.parent = root;
      const uniqueMaterials = new Set<Material>();
      for (const mesh of container.meshes) {
        mesh.isPickable = false;
        if (mesh.material) uniqueMaterials.add(mesh.material);
      }
      const materials = [...uniqueMaterials].map((material) => ({ material, alpha: material.alpha }));
      root.setEnabled(false);
      this.kits.set(kind, {
        kind, container, root, materials, elapsed: -1, duration: 1, yaw: 0, scale: 1,
      });
      console.info(`[WILDHAVEN] Visual V2 ${kind} effect kit ready.`);
    } catch (error) {
      console.warn(`[WILDHAVEN] Visual V2 ${kind} effect kit unavailable; lightweight fallback remains active.`, error);
    }
  }

  private activate(
    kind: VfxKind,
    position: Vector3,
    yaw: number,
    duration: number,
    scale: number,
  ): void {
    const kit = this.kits.get(kind);
    if (!kit || this.disposed) return;
    kit.elapsed = 0;
    kit.duration = duration;
    kit.yaw = yaw;
    kit.scale = scale;
    kit.root.position.copyFrom(position);
    kit.root.rotation.set(0, yaw, 0);
    kit.root.scaling.setAll(scale * 0.72);
    for (const entry of kit.materials) entry.material.alpha = entry.alpha;
    kit.root.setEnabled(true);
  }
}
