declare module '@babylonjs/core/Loading/sceneLoader' {
  import { AnimationGroup, Scene, TransformNode } from '@babylonjs/core';

  interface AssetContainer {
    rootNodes: TransformNode[];
    transformNodes: TransformNode[];
    animationGroups: AnimationGroup[];
    addAllToScene(): void;
    removeAllFromScene(): void;
    dispose(): void;
  }

  export function LoadAssetContainerAsync(url: string, scene: Scene): Promise<AssetContainer>;
}
