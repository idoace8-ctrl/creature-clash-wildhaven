declare module '@babylonjs/core/Loading/sceneLoader' {
  import { AnimationGroup, Mesh, Scene, TransformNode } from '@babylonjs/core';

  interface AssetContainer {
    rootNodes: TransformNode[];
    meshes: Mesh[];
    transformNodes: TransformNode[];
    animationGroups: AnimationGroup[];
    addAllToScene(): void;
    removeAllFromScene(): void;
    dispose(): void;
  }

  export function LoadAssetContainerAsync(url: string, scene: Scene): Promise<AssetContainer>;
}
