declare module '@babylonjs/core' {
  export class Vector3 {
    x: number; y: number; z: number;
    constructor(x?: number, y?: number, z?: number);
    static Forward(): Vector3;
    static Right(): Vector3;
    normalize(): Vector3;
  }
  export class Color3 {
    constructor(r?: number, g?: number, b?: number);
  }
  export class Color4 {
    constructor(r?: number, g?: number, b?: number, a?: number);
  }
  export class Engine {
    constructor(canvas: HTMLCanvasElement, antialias?: boolean, options?: Record<string, unknown>, adaptToDeviceRatio?: boolean);
    setHardwareScalingLevel(level: number): void;
    runRenderLoop(callback: () => void): void;
    stopRenderLoop(callback?: () => void): void;
    resize(): void;
    getDeltaTime(): number;
    getFps(): number;
    dispose(): void;
  }
  export class Scene {
    clearColor: Color4;
    activeCamera: ArcRotateCamera | null;
    constructor(engine: Engine);
    render(): void;
    dispose(): void;
  }
  export class TransformNode {
    name: string;
    position: Vector3;
    rotation: Vector3;
    scaling: Vector3;
    parent: TransformNode | null;
    rotationQuaternion: unknown | null;
    constructor(name: string, scene: Scene);
    setEnabled(enabled: boolean): void;
    dispose(doNotRecurse?: boolean, disposeMaterialAndTextures?: boolean): void;
  }
  export class AnimationGroup {
    name: string;
    start(loop?: boolean, speedRatio?: number): void;
    stop(): void;
  }
  export class Mesh {
    name: string;
    position: Vector3;
    rotation: Vector3;
    scaling: Vector3;
    material: StandardMaterial | null;
    parent: TransformNode | null;
    receiveShadows: boolean;
    isPickable: boolean;
    dispose(doNotRecurse?: boolean, disposeMaterialAndTextures?: boolean): void;
  }
  export class MeshBuilder {
    static CreateBox(name: string, options: Record<string, number>, scene: Scene): Mesh;
    static CreateSphere(name: string, options: Record<string, number>, scene: Scene): Mesh;
    static CreateCylinder(name: string, options: Record<string, number>, scene: Scene): Mesh;
    static CreateGround(name: string, options: Record<string, number>, scene: Scene): Mesh;
  }
  export class StandardMaterial {
    diffuseColor: Color3;
    specularColor: Color3;
    constructor(name: string, scene: Scene);
    dispose(forceDisposeEffect?: boolean, forceDisposeTextures?: boolean): void;
  }
  export class HemisphericLight {
    intensity: number;
    groundColor: Color3;
    constructor(name: string, direction: Vector3, scene: Scene);
    dispose(): void;
  }
  export class DirectionalLight {
    intensity: number;
    position: Vector3;
    constructor(name: string, direction: Vector3, scene: Scene);
    dispose(): void;
  }
  export class ShadowGenerator {
    useBlurExponentialShadowMap: boolean;
    blurKernel: number;
    constructor(size: number, light: DirectionalLight);
    addShadowCaster(mesh: Mesh): void;
    removeShadowCaster(mesh: Mesh): void;
    setDarkness(value: number): void;
    dispose(): void;
  }
  export class ArcRotateCamera {
    target: Vector3;
    lowerRadiusLimit: number | null;
    upperRadiusLimit: number | null;
    lowerBetaLimit: number | null;
    upperBetaLimit: number | null;
    panningSensibility: number;
    wheelPrecision: number;
    angularSensibilityX: number;
    angularSensibilityY: number;
    inertia: number;
    constructor(name: string, alpha: number, beta: number, radius: number, target: Vector3, scene: Scene);
    getDirection(axis: Vector3): Vector3;
    attachControl(canvas: HTMLCanvasElement, noPreventDefault?: boolean): void;
    detachControl(): void;
  }
}

declare module 'vite' {
  export function defineConfig(config: Record<string, unknown>): Record<string, unknown>;
}
