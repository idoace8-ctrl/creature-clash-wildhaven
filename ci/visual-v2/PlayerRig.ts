import {
  AnimationGroup,
  Color3,
  Mesh,
  MeshBuilder,
  Scene,
  ShadowGenerator,
  StandardMaterial,
  TransformNode,
  Vector3,
} from '@babylonjs/core';
import { LoadAssetContainerAsync } from '@babylonjs/core/Loading/sceneLoader';

/**
 * A more finished, stylized field-explorer avatar for the Visual V2 preview.
 * It remains deliberately modular so a future Blender/GLB skinned avatar can
 * replace it without changing PlayerController's root/updateAnimation contract.
 */
export class PlayerRig {
  readonly root: TransformNode;
  private readonly bodyPivot: TransformNode;
  private readonly headPivot: TransformNode;
  private readonly leftArm: TransformNode;
  private readonly rightArm: TransformNode;
  private readonly leftLeg: TransformNode;
  private readonly rightLeg: TransformNode;
  private elapsed = 0;
  private readonly materials: StandardMaterial[] = [];
  private readonly fallbackNodes: TransformNode[];
  private modelContainer: Awaited<ReturnType<typeof LoadAssetContainerAsync>> | null = null;
  private modelAnimations: AnimationGroup[] = [];
  private activeModelAnimation: AnimationGroup | null = null;
  private modelAnimationState: 'idle' | 'walk' | 'run' = 'idle';

  constructor(scene: Scene, shadows: ShadowGenerator) {
    this.root = new TransformNode('player-root', scene);
    this.root.name = 'wildhaven-field-explorer-root';

    const cloth = this.material(scene, 'explorer-cloth-teal', new Color3(0.075, 0.24, 0.23), 0.86);
    const clothLight = this.material(scene, 'explorer-cloth-sage', new Color3(0.26, 0.39, 0.29), 0.9);
    const leather = this.material(scene, 'explorer-worn-leather', new Color3(0.25, 0.13, 0.075), 0.92);
    const leatherLight = this.material(scene, 'explorer-leather-edge', new Color3(0.43, 0.25, 0.12), 0.82);
    const skin = this.material(scene, 'explorer-warm-skin', new Color3(0.72, 0.48, 0.32), 0.78);
    const hair = this.material(scene, 'explorer-chestnut-hair', new Color3(0.13, 0.075, 0.045), 0.9);
    const dark = this.material(scene, 'explorer-boot-charcoal', new Color3(0.075, 0.085, 0.075), 0.84);
    const gold = this.material(scene, 'explorer-brass-detail', new Color3(0.72, 0.48, 0.19), 0.38, 0.18);
    const eyeWhite = this.material(scene, 'explorer-eye-ivory', new Color3(0.91, 0.88, 0.75), 0.35);
    const eyeDark = this.material(scene, 'explorer-eye-dark', new Color3(0.035, 0.045, 0.04), 0.22);

    this.bodyPivot = new TransformNode('explorer-body-pivot', scene);
    this.bodyPivot.position.y = 1.18;
    this.bodyPivot.parent = this.root;

    this.headPivot = new TransformNode('explorer-head-pivot', scene);
    this.headPivot.position = new Vector3(0, 0.73, 0.02);
    this.headPivot.parent = this.bodyPivot;

    this.leftArm = new TransformNode('explorer-arm-left-pivot', scene);
    this.leftArm.position = new Vector3(-0.43, 0.27, 0.015);
    this.leftArm.parent = this.bodyPivot;
    this.rightArm = new TransformNode('explorer-arm-right-pivot', scene);
    this.rightArm.position = new Vector3(0.43, 0.27, 0.015);
    this.rightArm.parent = this.bodyPivot;

    this.leftLeg = new TransformNode('explorer-leg-left-pivot', scene);
    this.leftLeg.position = new Vector3(-0.205, 0.79, 0);
    this.leftLeg.parent = this.root;
    this.rightLeg = new TransformNode('explorer-leg-right-pivot', scene);
    this.rightLeg.position = new Vector3(0.205, 0.79, 0);
    this.rightLeg.parent = this.root;

    // Layered jacket and practical waist gear.
    this.sphere(scene, shadows, 'explorer-jacket-torso', this.bodyPivot, cloth, new Vector3(0, 0.03, 0),
      new Vector3(0.43, 0.53, 0.30), 20);
    this.cylinder(scene, shadows, 'explorer-coat-hem', this.bodyPivot, cloth,
      new Vector3(0, -0.24, 0), 0.60, 0.82, 0.43, 18);
    this.sphere(scene, shadows, 'explorer-chest-panel', this.bodyPivot, clothLight,
      new Vector3(0, 0.12, 0.275), new Vector3(0.22, 0.36, 0.045), 16);
    this.sphere(scene, shadows, 'explorer-shoulder-left', this.bodyPivot, clothLight,
      new Vector3(-0.37, 0.37, 0), new Vector3(0.18, 0.19, 0.20), 14);
    this.sphere(scene, shadows, 'explorer-shoulder-right', this.bodyPivot, clothLight,
      new Vector3(0.37, 0.37, 0), new Vector3(0.18, 0.19, 0.20), 14);

    const belt = MeshBuilder.CreateTorus('explorer-leather-belt', {
      diameter: 0.70, thickness: 0.075, tessellation: 20,
    }, scene);
    this.attach(belt, shadows, this.bodyPivot, leather, new Vector3(0, -0.16, 0));
    const buckle = MeshBuilder.CreateBox('explorer-brass-buckle', {
      width: 0.16, height: 0.14, depth: 0.055,
    }, scene);
    this.attach(buckle, shadows, this.bodyPivot, gold, new Vector3(0, -0.16, 0.315));
    this.sphere(scene, shadows, 'explorer-left-utility-pouch', this.bodyPivot, leatherLight,
      new Vector3(-0.34, -0.19, 0.04), new Vector3(0.13, 0.15, 0.12), 12);
    this.sphere(scene, shadows, 'explorer-right-utility-pouch', this.bodyPivot, leather,
      new Vector3(0.34, -0.19, 0.04), new Vector3(0.12, 0.14, 0.11), 12);

    // Pack, bedroll and a small brass compass.
    const pack = MeshBuilder.CreateBox('explorer-field-pack', {
      width: 0.42, height: 0.52, depth: 0.22,
    }, scene);
    this.attach(pack, shadows, this.bodyPivot, leather, new Vector3(0, 0.12, -0.31));
    const packFlap = MeshBuilder.CreateBox('explorer-field-pack-flap', {
      width: 0.34, height: 0.15, depth: 0.035,
    }, scene);
    this.attach(packFlap, shadows, this.bodyPivot, leatherLight, new Vector3(0, 0.36, -0.435));
    const bedroll = MeshBuilder.CreateCylinder('explorer-bedroll', {
      height: 0.42, diameter: 0.16, tessellation: 12,
    }, scene);
    bedroll.rotation.z = Math.PI / 2;
    this.attach(bedroll, shadows, this.bodyPivot, clothLight, new Vector3(0, 0.48, -0.32));
    const compass = MeshBuilder.CreateCylinder('explorer-compass', {
      height: 0.045, diameter: 0.17, tessellation: 20,
    }, scene);
    this.attach(compass, shadows, this.bodyPivot, gold, new Vector3(0.15, 0.21, 0.31));
    compass.rotation.x = Math.PI / 2;

    // Neck wrap and a short scarf tail create the hero's signature silhouette.
    const scarfRing = MeshBuilder.CreateTorus('explorer-scarf-wrap', {
      diameter: 0.63, thickness: 0.12, tessellation: 24,
    }, scene);
    this.attach(scarfRing, shadows, this.bodyPivot, gold, new Vector3(0, 0.51, 0.015));
    const scarfTail = MeshBuilder.CreateBox('explorer-scarf-tail', {
      width: 0.14, height: 0.52, depth: 0.075,
    }, scene);
    this.attach(scarfTail, shadows, this.bodyPivot, clothLight, new Vector3(-0.31, 0.20, -0.11));
    scarfTail.rotation.z = -0.38;

    // Head, hair cap, face and readable expression.
    this.cylinder(scene, shadows, 'explorer-neck', this.bodyPivot, skin,
      new Vector3(0, 0.57, 0.015), 0.19, 0.19, 0.22, 14);
    this.sphere(scene, shadows, 'explorer-head', this.headPivot, skin,
      new Vector3(0, 0, 0.035), new Vector3(0.29, 0.34, 0.275), 20);
    this.sphere(scene, shadows, 'explorer-hair-cap', this.headPivot, hair,
      new Vector3(0, 0.17, -0.005), new Vector3(0.30, 0.19, 0.285), 18);
    this.sphere(scene, shadows, 'explorer-hair-fringe', this.headPivot, hair,
      new Vector3(0, 0.04, 0.255), new Vector3(0.23, 0.11, 0.10), 16);
    for (const side of [-1, 1]) {
      this.sphere(scene, shadows, `explorer-ear-${side}`, this.headPivot, skin,
        new Vector3(side * 0.285, -0.02, 0.00), new Vector3(0.075, 0.12, 0.08), 12);
      this.sphere(scene, shadows, `explorer-eye-white-${side}`, this.headPivot, eyeWhite,
        new Vector3(side * 0.105, 0.015, 0.285), new Vector3(0.065, 0.052, 0.024), 12);
      this.sphere(scene, shadows, `explorer-eye-pupil-${side}`, this.headPivot, eyeDark,
        new Vector3(side * 0.105, 0.012, 0.307), new Vector3(0.026, 0.034, 0.014), 10);
      this.sphere(scene, shadows, `explorer-brow-${side}`, this.headPivot, hair,
        new Vector3(side * 0.105, 0.095, 0.276), new Vector3(0.075, 0.025, 0.025), 10);
    }
    this.sphere(scene, shadows, 'explorer-nose', this.headPivot, skin,
      new Vector3(0, -0.065, 0.302), new Vector3(0.045, 0.055, 0.04), 10);

    // Articulated arms. Geometry is attached to pivots for a clean walk cycle.
    for (const [side, pivot, label] of [
      [-1, this.leftArm, 'left'],
      [1, this.rightArm, 'right'],
    ] as const) {
      this.sphere(scene, shadows, `explorer-${label}-shoulder`, pivot, clothLight,
        new Vector3(0, -0.02, 0), new Vector3(0.17, 0.18, 0.18), 14);
      this.cylinder(scene, shadows, `explorer-${label}-upper-arm`, pivot, cloth,
        new Vector3(0, -0.24, 0), 0.17, 0.19, 0.40, 12);
      this.sphere(scene, shadows, `explorer-${label}-elbow`, pivot, leatherLight,
        new Vector3(0, -0.45, 0.015), new Vector3(0.11, 0.11, 0.11), 12);
      this.cylinder(scene, shadows, `explorer-${label}-forearm`, pivot, clothLight,
        new Vector3(0, -0.57, 0.015), 0.13, 0.16, 0.28, 12);
      this.sphere(scene, shadows, `explorer-${label}-glove`, pivot, leather,
        new Vector3(0, -0.76, 0.045), new Vector3(0.12, 0.13, 0.13), 12);
      void side;
    }

    // Articulated legs, gait pivots and sturdy trail boots.
    for (const [pivot, label] of [[this.leftLeg, 'left'], [this.rightLeg, 'right']] as const) {
      this.sphere(scene, shadows, `explorer-${label}-thigh`, pivot, cloth,
        new Vector3(0, -0.17, 0), new Vector3(0.16, 0.24, 0.17), 14);
      this.cylinder(scene, shadows, `explorer-${label}-shin`, pivot, clothLight,
        new Vector3(0, -0.42, 0.01), 0.14, 0.17, 0.37, 12);
      this.sphere(scene, shadows, `explorer-${label}-knee-guard`, pivot, leatherLight,
        new Vector3(0, -0.35, 0.105), new Vector3(0.12, 0.13, 0.06), 12);
      this.sphere(scene, shadows, `explorer-${label}-boot`, pivot, dark,
        new Vector3(0, -0.68, 0.12), new Vector3(0.18, 0.15, 0.27), 14);
      const sole = MeshBuilder.CreateCylinder(`explorer-${label}-boot-sole`, {
        height: 0.07, diameterTop: 0.30, diameterBottom: 0.34, tessellation: 14,
      }, scene);
      sole.scaling.z = 1.12;
      this.attach(sole, shadows, pivot, leather, new Vector3(0, -0.77, 0.12));
    }
    this.fallbackNodes = [this.bodyPivot, this.leftArm, this.rightArm, this.leftLeg, this.rightLeg];
    void this.loadRiggedModel(scene, shadows);
  }

  private async loadRiggedModel(scene: Scene, shadows: ShadowGenerator): Promise<void> {
    let pendingContainer: Awaited<ReturnType<typeof LoadAssetContainerAsync>> | null = null;
    try {
      const container = await LoadAssetContainerAsync('assets/characters/wildhaven_explorer_v2.glb', scene);
      pendingContainer = container;
      container.addAllToScene();
      for (const node of container.rootNodes) node.parent = this.root;
      for (const mesh of container.meshes) {
        mesh.isPickable = false;
        mesh.receiveShadows = true;
        shadows.addShadowCaster(mesh);
      }
      this.modelAnimations = container.animationGroups;
      const actionNames = this.modelAnimations.map((group) => group.name);
      if (
        this.modelAnimations.length < 3 ||
        !actionNames.some((name) => name.includes('Explorer_Idle')) ||
        !actionNames.some((name) => name.includes('Explorer_Walk')) ||
        !actionNames.some((name) => name.includes('Explorer_Run'))
      ) {
        throw new Error('Explorer V2 GLB is missing one or more idle/walk/run animation groups: ' + actionNames.join(', '));
      }
      this.modelContainer = container;
      pendingContainer = null;
      for (const fallback of this.fallbackNodes) fallback.setEnabled(false);
      this.playModelAnimation('idle');
      console.info('[WILDHAVEN] Rigged Explorer V2 loaded with', this.modelAnimations.length, 'animation groups.');
    } catch (error) {
      if (pendingContainer) {
        pendingContainer.removeAllFromScene();
        pendingContainer.dispose();
      }
      console.warn('[WILDHAVEN] Rigged Explorer V2 unavailable; using the procedural explorer fallback.', error);
    }
  }

  private playModelAnimation(state: 'idle' | 'walk' | 'run'): void {
    const targetName = state === 'idle' ? 'Explorer_Idle' : state === 'walk' ? 'Explorer_Walk' : 'Explorer_Run';
    const next = this.modelAnimations.find((group) => group.name.includes(targetName));
    if (!next || next === this.activeModelAnimation) return;
    for (const group of this.modelAnimations) {
      if (group !== next) group.stop();
    }
    next.start(true);
    this.activeModelAnimation = next;
    this.modelAnimationState = state;
  }

  updateAnimation(deltaSeconds: number, movementAmount: number): void {
    this.elapsed += deltaSeconds;
    const amount = Math.min(1, Math.max(0, movementAmount));
    if (this.modelContainer) {
      const nextState = amount > 0.72 ? 'run' : amount > 0.06 ? 'walk' : 'idle';
      if (nextState !== this.modelAnimationState) this.playModelAnimation(nextState);
      return;
    }
    const gait = Math.sin(this.elapsed * 9.6) * amount;
    this.leftLeg.rotation.x = gait * 0.52;
    this.rightLeg.rotation.x = -gait * 0.52;
    this.leftArm.rotation.x = -gait * 0.30;
    this.rightArm.rotation.x = gait * 0.30;
    this.bodyPivot.position.y = 1.18 + Math.abs(Math.sin(this.elapsed * 9.6)) * 0.045 * amount;
    this.bodyPivot.rotation.z = Math.sin(this.elapsed * 4.8) * 0.02 * amount;
    this.headPivot.rotation.z = Math.sin(this.elapsed * 2.4) * 0.018;
  }

  dispose(): void {
    if (this.modelContainer) {
      for (const group of this.modelAnimations) group.stop();
      this.modelContainer.removeAllFromScene();
      this.modelContainer.dispose();
      this.modelContainer = null;
    }
    this.root.dispose(false, true);
    for (const material of this.materials) material.dispose();
  }

  private material(
    scene: Scene,
    name: string,
    color: Color3,
    roughness: number,
    metallic = 0,
  ): StandardMaterial {
    const result = new StandardMaterial(name, scene);
    result.diffuseColor = color;
    result.specularPower = Math.round(128 * (1 - Math.min(1, Math.max(0, roughness))) + 8);
    result.specularColor = new Color3(
      0.09 + color.r * metallic * 0.28,
      0.09 + color.g * metallic * 0.28,
      0.09 + color.b * metallic * 0.28,
    );
    this.materials.push(result);
    return result;
  }

  private sphere(
    scene: Scene,
    shadows: ShadowGenerator,
    name: string,
    parent: TransformNode,
    material: StandardMaterial,
    position: Vector3,
    scale: Vector3,
    segments = 16,
  ): Mesh {
    const mesh = MeshBuilder.CreateSphere(name, { diameter: 1, segments }, scene);
    mesh.scaling.copyFrom(scale);
    return this.attach(mesh, shadows, parent, material, position);
  }

  private cylinder(
    scene: Scene,
    shadows: ShadowGenerator,
    name: string,
    parent: TransformNode,
    material: StandardMaterial,
    position: Vector3,
    topDiameter: number,
    bottomDiameter: number,
    height: number,
    tessellation = 12,
  ): Mesh {
    const mesh = MeshBuilder.CreateCylinder(name, {
      height,
      diameterTop: topDiameter,
      diameterBottom: bottomDiameter,
      tessellation,
    }, scene);
    return this.attach(mesh, shadows, parent, material, position);
  }

  private attach(
    mesh: Mesh,
    shadows: ShadowGenerator,
    parent: TransformNode,
    material: StandardMaterial,
    position: Vector3,
  ): Mesh {
    mesh.material = material;
    mesh.parent = parent;
    mesh.position.copyFrom(position);
    mesh.receiveShadows = true;
    mesh.isPickable = false;
    shadows.addShadowCaster(mesh);
    return mesh;
  }
}
