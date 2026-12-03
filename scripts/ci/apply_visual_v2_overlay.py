#!/usr/bin/env python3
"""Apply the isolated Emerald Meadows Visual V2 runtime overlay to Foundation 0.8."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path


def replace_once(path: Path, old: str, new: str) -> None:
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one patch target, found {count}: {old[:90]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: apply_visual_v2_overlay.py <Foundation-0.8-project-dir>")
    root = Path(sys.argv[1]).resolve()
    repo_root = Path.cwd()
    required = [
        root / "src/app/GameApp.ts",
        root / "src/creatures/ZephyraCompanion.ts",
        root / "src/creatures/AquorisAsset.ts",
        root / "src/gameplay/TrainingSentinelVisual.ts",
        root / "src/gameplay/AquorisVisualEffects.ts",
    ]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise SystemExit("Foundation 0.8 files are missing: " + ", ".join(missing))

    player_rig_overlay = repo_root / "ci/visual-v2/PlayerRig.ts"
    styles_overlay = repo_root / "ci/visual-v2/styles-v2.css"
    effects_overlay = repo_root / "ci/visual-v2/WildhavenV2Effects.ts"
    if not player_rig_overlay.is_file() or not styles_overlay.is_file() or not effects_overlay.is_file():
        raise SystemExit("Visual V2 player rig, effects or styles overlay is missing")
    shutil.copy2(player_rig_overlay, root / "src/player/PlayerRig.ts")
    shutil.copy2(styles_overlay, root / "src/visual-v2.css")
    shutil.copy2(effects_overlay, root / "src/gameplay/WildhavenV2Effects.ts")
    replace_once(
        root / "src/main.ts",
        "import './styles.css';",
        "import './styles.css';\nimport './visual-v2.css';",
    )

    world_overlay = repo_root / "ci/visual-v2/WildhavenWorld.ts"
    if not world_overlay.is_file():
        raise SystemExit("Visual V2 WildhavenWorld overlay is missing")
    shutil.copy2(world_overlay, root / "src/world/WildhavenWorld.ts")

    index_file = root / "index.html"
    replace_once(
        index_file,
        '<button id="aquoris-bond-button" type="button">BAĞ KUR</button>',
        '<button id="aquoris-bond-button" type="button">AQUORIS BAĞI</button>',
    )
    replace_once(
        index_file,
        '<button id="zephyra-bond-button" type="button">BAĞ KUR</button>',
        '<button id="zephyra-bond-button" type="button">RÜZGÂR BAĞI</button>',
    )

    app = root / "src/app/GameApp.ts"
    replace_once(
        app,
        "import { AquorisVisualEffects } from '../gameplay/AquorisVisualEffects';",
        "import { AquorisVisualEffects } from '../gameplay/AquorisVisualEffects';\nimport { WildhavenV2Effects } from '../gameplay/WildhavenV2Effects';",
    )
    replace_once(
        app,
        "  private readonly effects: AquorisVisualEffects;",
        "  private readonly effects: AquorisVisualEffects;\n  private readonly visualV2Effects: WildhavenV2Effects;",
    )
    replace_once(
        app,
        "    this.effects = new AquorisVisualEffects(this.scene);",
        "    this.effects = new AquorisVisualEffects(this.scene);\n    this.visualV2Effects = new WildhavenV2Effects(this.scene);",
    )
    replace_once(
        app,
        "    this.bondCallback = () => this.zephyra?.playBond();",
        """    this.bondCallback = () => {
      this.zephyra?.playBond();
      this.visualV2Effects.playBond(this.player.root.position);
    };""",
    )
    replace_once(
        app,
        "    this.glideCallback = () => this.zephyra?.playGlide();",
        """    this.glideCallback = () => {
      this.zephyra?.playGlide();
      this.visualV2Effects.playWind(this.player.root.position, this.player.root.rotation.y);
    };""",
    )
    replace_once(
        app,
        "    this.effects.dispose();",
        "    this.effects.dispose();\n    this.visualV2Effects.dispose();",
    )
    replace_once(
        app,
        "    this.effects.update(deltaSeconds);",
        "    this.effects.update(deltaSeconds);\n    this.visualV2Effects.update(deltaSeconds);",
    )
    replace_once(
        app,
        "    this.effects.playHeal(this.player.root.position);\n    this.saveGame();",
        "    this.effects.playHeal(this.player.root.position);\n    this.visualV2Effects.playWater(this.player.root.position);\n    this.saveGame();",
    )
    replace_once(
        app,
        """    this.effects.playWaterPulse(
      new Vector3(originWorld.x, this.aquoris.transformNode.position.y + 0.8, originWorld.z),""",
        """    this.effects.playWaterPulse(
      new Vector3(originWorld.x, this.aquoris.transformNode.position.y + 0.8, originWorld.z),""",
    )
    replace_once(
        app,
        """      new Vector3(this.sentinel.position.x, this.sentinel.position.y + 2.35, this.sentinel.position.z),
    );
    this.sentinel.setHealthState""",
        """      new Vector3(this.sentinel.position.x, this.sentinel.position.y + 2.35, this.sentinel.position.z),
    );
    this.visualV2Effects.playWater(this.sentinel.position);
    this.sentinel.setHealthState""",
    )
    replace_once(
        app,
        """    this.aquoris.playSupportAction('Bond');
    this.hud.setStatus('Aquoris ile bağın güçlendi');""",
        """    this.aquoris.playSupportAction('Bond');
    this.visualV2Effects.playBond(this.player.root.position);
    this.hud.setStatus('Aquoris ile bağın güçlendi');""",
    )
    replace_once(
        app,
        "    this.player.root.position = new Vector3(saved?.player.x ?? 0, 0, saved?.player.z ?? -2);",
        """    const initialX = saved?.player.x ?? 0;
    const initialZ = saved?.player.z ?? -16;
    this.player.root.position = new Vector3(initialX, this.world.getGroundHeight(initialX, initialZ), initialZ);""",
    )
    replace_once(
        app,
        """    this.playerController.update(deltaSeconds, controls, this.camera, this.world.obstacles);
    const playerPosition = this.player.root.position;
    this.camera.target.x = playerPosition.x;
    this.camera.target.y = 1.15;
    this.camera.target.z = playerPosition.z;
    this.zephyra?.update(deltaSeconds, playerPosition.x, playerPosition.z, this.player.root.rotation.y);
    this.aquoris?.updateFollow(deltaSeconds, playerPosition.x, playerPosition.z, this.player.root.rotation.y);""",
        """    this.playerController.update(deltaSeconds, controls, this.camera, this.world.obstacles);
    const playerPosition = this.player.root.position;
    playerPosition.y = this.world.getGroundHeight(playerPosition.x, playerPosition.z);
    this.camera.target.x = playerPosition.x;
    this.camera.target.y = playerPosition.y + 1.15;
    this.camera.target.z = playerPosition.z;
    const groundHeightAt = (x: number, z: number): number => this.world.getGroundHeight(x, z);
    this.zephyra?.update(deltaSeconds, playerPosition.x, playerPosition.z, this.player.root.rotation.y, groundHeightAt);
    this.aquoris?.updateFollow(deltaSeconds, playerPosition.x, playerPosition.z, this.player.root.rotation.y, groundHeightAt);
    this.sentinel.setGroundHeight(this.world.getGroundHeight(this.sentinel.position.x, this.sentinel.position.z));""",
    )

    zephyra = root / "src/creatures/ZephyraCompanion.ts"
    replace_once(
        zephyra,
        "  update(deltaSeconds: number, playerX: number, playerZ: number, playerYaw: number): void {",
        """  update(
    deltaSeconds: number,
    playerX: number,
    playerZ: number,
    playerYaw: number,
    groundHeightAt: (worldX: number, worldZ: number) => number = () => 0,
  ): void {""",
    )
    replace_once(
        zephyra,
        """    this.root.position.x = importedLocal.x;
    this.root.position.z = importedLocal.z;

    if (distance > 0.22)""",
        """    this.root.position.x = importedLocal.x;
    this.root.position.y = groundHeightAt(next.x, next.z) + 0.05;
    this.root.position.z = importedLocal.z;

    if (distance > 0.22)""",
    )

    aquoris = root / "src/creatures/AquorisAsset.ts"
    replace_once(
        aquoris,
        "  updateFollow(deltaSeconds: number, playerX: number, playerZ: number, playerYaw: number): void {",
        """  updateFollow(
    deltaSeconds: number,
    playerX: number,
    playerZ: number,
    playerYaw: number,
    groundHeightAt: (worldX: number, worldZ: number) => number = () => 0,
  ): void {""",
    )
    replace_once(
        aquoris,
        """    this.root.position.x = imported.x;
    this.root.position.z = imported.z;
    this.root.position.y = 0.58 + Math.sin(this.elapsed * 2.2) * 0.13;""",
        """    this.root.position.x = imported.x;
    this.root.position.z = imported.z;
    const worldPosition = importedLocalPointToWorld(imported);
    this.root.position.y = groundHeightAt(worldPosition.x, worldPosition.z) + 0.58 + Math.sin(this.elapsed * 2.2) * 0.13;""",
    )

    sentinel = root / "src/gameplay/TrainingSentinelVisual.ts"
    replace_once(
        sentinel,
        """  update(deltaSeconds: number, playerX: number, playerZ: number): SentinelTickResult {""",
        """  setGroundHeight(height: number): void {
    this.position.y = height;
    this.root.position.y = height;
  }

  update(deltaSeconds: number, playerX: number, playerZ: number): SentinelTickResult {""",
    )

    effects = root / "src/gameplay/AquorisVisualEffects.ts"
    replace_once(
        effects,
        "    const origin = new Vector3(playerPosition.x, 0.75, playerPosition.z);",
        "    const origin = new Vector3(playerPosition.x, playerPosition.y + 0.75, playerPosition.z);",
    )

    print("Visual V2 runtime overlay applied:")
    for path in [app, zephyra, aquoris, sentinel, effects, root / "src/world/WildhavenWorld.ts"]:
        print(" -", path.relative_to(root))


if __name__ == "__main__":
    main()
