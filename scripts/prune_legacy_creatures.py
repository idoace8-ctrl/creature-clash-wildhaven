from pathlib import Path
import json
import re
import shutil

from prune_game_runtime import prune_game_runtime


def prune_legacy_creatures(root: Path) -> list[str]:
    root = Path(root)
    changes = prune_game_runtime(root)

    # Keep a lightweight player/Zephyra HUD; remove all references to the retired support unit and training target.
    hud = """export class Hud {
  private readonly fpsElement: HTMLElement;
  private readonly statusElement: HTMLElement;
  private readonly loadingOverlay: HTMLElement;
  private readonly pauseOverlay: HTMLElement;
  private readonly fatalOverlay: HTMLElement;
  private readonly fatalMessage: HTMLElement;
  private readonly playerHpFill: HTMLElement;
  private readonly playerHpText: HTMLElement;
  private lastFpsUpdate = 0;
  private lastPlayerHpFill = '';
  private lastPlayerHpLabel = '';

  constructor() {
    this.fpsElement = requiredElement('fps-readout');
    this.statusElement = requiredElement('status-readout');
    this.loadingOverlay = requiredElement('loading-overlay');
    this.pauseOverlay = requiredElement('pause-overlay');
    this.fatalOverlay = requiredElement('fatal-overlay');
    this.fatalMessage = requiredElement('fatal-message');
    this.playerHpFill = requiredElement('player-hp-fill');
    this.playerHpText = requiredElement('player-hp-text');
  }

  updateFps(fps: number, elapsedSeconds: number): void {
    this.lastFpsUpdate += elapsedSeconds;
    if (this.lastFpsUpdate < 0.4) return;
    this.lastFpsUpdate = 0;
    const safeFps = Number.isFinite(fps) ? Math.round(fps) : 0;
    this.fpsElement.textContent = 'FPS: ' + safeFps;
    this.fpsElement.classList.toggle('fps-low', safeFps > 0 && safeFps < 28);
  }

  setStatus(message: string): void {
    this.statusElement.textContent = message;
  }

  setPlayerHp(current: number, maximum: number): void {
    const hp = Math.max(0, Math.min(maximum, current));
    const ratio = maximum > 0 ? hp / maximum : 0;
    const width = (ratio * 100) + '%';
    const label = Math.ceil(hp) + ' / ' + maximum;
    if (width !== this.lastPlayerHpFill) {
      this.playerHpFill.style.width = width;
      this.lastPlayerHpFill = width;
    }
    this.playerHpFill.classList.toggle('hp-critical', ratio <= 0.28);
    if (label !== this.lastPlayerHpLabel) {
      this.playerHpText.textContent = label;
      this.lastPlayerHpLabel = label;
    }
  }

  hideLoading(): void {
    this.loadingOverlay.classList.add('hidden');
  }

  setPaused(paused: boolean): void {
    this.pauseOverlay.classList.toggle('hidden', !paused);
  }

  showFatal(message: string): void {
    this.fatalMessage.textContent = message;
    this.fatalOverlay.classList.remove('hidden');
    this.loadingOverlay.classList.add('hidden');
  }
}

function requiredElement(id: string): HTMLElement {
  const element = document.getElementById(id);
  if (!element) throw new Error('Gerekli arayüz öğesi bulunamadı: #' + id);
  return element;
}
"""
    (root / "src/ui/Hud.ts").write_text(hud, encoding="utf-8")
    changes.append("Replaced mixed-creature HUD with player/Zephyra exploration HUD")

    # Remove old creature and Stone Guardian controls from the HTML.
    html_path = root / "index.html"
    html = html_path.read_text(encoding="utf-8")
    html = re.sub(r'\s*<div class="companion-line">(?:(?!</div>).)*id="aquoris-party-state".*?</div>\s*', "\n", html, flags=re.S | re.I)
    html = re.sub(r'\s*<section id="target-panel".*?</section>\s*', "\n", html, flags=re.S | re.I)
    html = re.sub(r'\s*<div id="aquoris-actions".*?</div>\s*', "\n", html, flags=re.S | re.I)
    html = html.replace("SAHA EKİBİ", "KEŞİF EKİBİ")
    html = html.replace("Oyuncu ve takım durumu", "Oyuncu ve yoldaş durumu")
    html = html.replace("yaratık macerası ve destek savaşı prototipi", "keşif macerası ve Zephyra yoldaşlığı")
    legacy_html = ("aquoris", "pyroclaw", "taş muhafızı", "target-panel", "water-pulse")
    if any(token in html.lower() for token in legacy_html):
        raise RuntimeError("Retired creature or training-target UI remains in index.html")
    html_path.write_text(html, encoding="utf-8")
    changes.append("Removed Aquoris controls and Stone Guardian panel from the game UI")

    # Extract player health from the former creature-specific support module.
    vitals = """/** Generic player health state, independent of creature abilities. */
function safeAmount(value: number): number {
  return Number.isFinite(value) ? Math.max(0, value) : 0;
}

export class PlayerVitals {
  readonly maxHp: number;
  private hp: number;

  constructor(maxHp = 100, currentHp = maxHp) {
    this.maxHp = Math.max(1, safeAmount(maxHp));
    this.hp = Math.min(this.maxHp, safeAmount(currentHp));
  }

  get currentHp(): number { return this.hp; }
  get ratio(): number { return this.hp / this.maxHp; }
  get isAlive(): boolean { return this.hp > 0; }

  damage(amount: number): number {
    const applied = Math.min(this.hp, safeAmount(amount));
    this.hp -= applied;
    return applied;
  }

  heal(amount: number): number {
    if (!this.isAlive) return 0;
    const restored = Math.min(this.maxHp - this.hp, safeAmount(amount));
    this.hp += restored;
    return restored;
  }

  restore(value: number): void {
    this.hp = Math.min(this.maxHp, safeAmount(value));
  }
}
"""
    (root / "src/gameplay/PlayerVitals.ts").write_text(vitals, encoding="utf-8")

    save_store = """export interface GameSaveData {
  version: 1;
  savedAt: number;
  player: { x: number; z: number; hp: number };
  party: { zephyra: boolean };
}

export interface KeyValueStorage {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
}

export const GAME_SAVE_KEY = 'creature-clash-wildhaven-save-v1';

export class GameSaveStore {
  private readonly storage: KeyValueStorage;
  private readonly key: string;

  constructor(storage: KeyValueStorage, key = GAME_SAVE_KEY) {
    this.storage = storage;
    this.key = key;
  }

  load(): GameSaveData | null {
    try {
      const raw = this.storage.getItem(this.key);
      return raw ? validateSave(JSON.parse(raw)) : null;
    } catch {
      return null;
    }
  }

  save(data: GameSaveData): boolean {
    const safe = validateSave(data);
    if (!safe) return false;
    try {
      this.storage.setItem(this.key, JSON.stringify(safe));
      return true;
    } catch {
      return false;
    }
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function finite(value: unknown): value is number {
  return typeof value === 'number' && Number.isFinite(value);
}

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

export function validateSave(value: unknown): GameSaveData | null {
  if (!isRecord(value) || value.version !== 1) return null;
  const player = value.player;
  const party = value.party;
  if (!isRecord(player) || !isRecord(party)) return null;
  if (!finite(player.x) || !finite(player.z) || !finite(player.hp)) return null;
  if (typeof party.zephyra !== 'boolean') return null;
  const savedAt = finite(value.savedAt) ? Math.max(0, value.savedAt) : 0;
  return {
    version: 1,
    savedAt,
    player: {
      x: clamp(player.x, -38, 38),
      z: clamp(player.z, -38, 38),
      hp: clamp(player.hp, 0, 100),
    },
    party: { zephyra: party.zephyra },
  };
}
"""
    (root / "src/gameplay/GameSaveStore.ts").write_text(save_store, encoding="utf-8")
    changes.append("Migrated local saves to player + Zephyra only; legacy extra fields are ignored")

    # Drop legacy code, old GLBs and creature-specific generation scripts.
    retired_paths = [
        "src/creatures/AquorisAsset.ts",
        "src/creatures/PyroclawAsset.ts",
        "src/gameplay/AquorisVisualEffects.ts",
        "src/gameplay/TrainingSentinelVisual.ts",
        "src/gameplay/SupportCombat.ts",
        "assets/creatures/aquoris",
        "assets/creatures/pyroclaw",
        "public/assets/creatures/aquoris",
        "public/assets/creatures/pyroclaw",
        "tests/aquoris-glb.test.mjs",
        "tests/pyroclaw-glb.test.mjs",
        "tests/support-combat.test.mjs",
        "scripts/generate_aquoris_hd.py",
        "scripts/generate_pyroclaw_hd.py",
        "scripts/render_aquoris_preview.py",
        "scripts/render_pyroclaw_preview.py",
    ]
    for relative in retired_paths:
        target = root / relative
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
    changes.append("Removed Aquoris, Pyroclaw and Stone Guardian runtime modules, models and old generation tools")

    # Remove obsolete build commands, but preserve all Zephyra and world commands.
    package_path = root / "package.json"
    package = json.loads(package_path.read_text(encoding="utf-8"))
    scripts = package.get("scripts", {})
    for key in list(scripts):
        if "aquoris" in key.lower() or "pyroclaw" in key.lower():
            del scripts[key]
    if "test:gameplay" in scripts:
        scripts["test:gameplay"] = "node --experimental-strip-types --test tests/player-vitals.test.mjs tests/game-save.test.mjs"
    package["scripts"] = scripts
    package["description"] = "CREATURE CLASH: WILDHAVEN - Foundation 0.8 exploration game with Zephyra V7 as its sole active creature"
    package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Replace the broad old contract with the new single-creature contract.
    project_contract = """import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

test('Zephyra is the only creature shipped in both asset roots', () => {
  for (const base of ['assets/creatures', 'public/assets/creatures']) {
    assert.deepEqual(fs.readdirSync(path.join(root, base)).filter((name) =>
      fs.statSync(path.join(root, base, name)).isDirectory()).sort(), ['zephyra']);
  }
});

test('main runtime only loads and updates Zephyra', () => {
  const game = fs.readFileSync(path.join(root, 'src/app/GameApp.ts'), 'utf8');
  assert.ok(game.includes('ZephyraCompanion.load'));
  assert.ok(game.includes('this.zephyra?.update'));
  for (const retired of ['Aquoris', 'aquoris', 'Pyroclaw', 'pyroclaw', 'TrainingSentinel', 'targetVitals']) {
    assert.ok(!game.includes(retired), 'legacy runtime reference remains: ' + retired);
  }
});

test('retired creature and training-target controls are absent from HTML', () => {
  const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8').toLowerCase();
  for (const retired of ['aquoris', 'pyroclaw', 'taş muhafızı', 'target-panel', 'water-pulse']) {
    assert.ok(!html.includes(retired), 'legacy UI reference remains: ' + retired);
  }
  assert.ok(html.includes('zephyra'));
});
"""
    (root / "tests/project-contract.test.mjs").write_text(project_contract, encoding="utf-8")

    save_test = """import test from 'node:test';
import assert from 'node:assert/strict';
import { GameSaveStore, validateSave } from '../src/gameplay/GameSaveStore.ts';

class MemoryStorage {
  value = null;
  getItem() { return this.value; }
  setItem(_key, value) { this.value = value; }
}

const valid = {
  version: 1, savedAt: 12,
  player: { x: 2, z: -3, hp: 82 },
  party: { zephyra: true },
};

test('save round trip keeps player and Zephyra state', () => {
  const storage = new MemoryStorage();
  const store = new GameSaveStore(storage);
  assert.equal(store.save(valid), true);
  assert.deepEqual(store.load(), valid);
});

test('legacy save migration ignores retired Aquoris and target fields', () => {
  const storage = new MemoryStorage();
  storage.value = JSON.stringify({ ...valid, target: { hp: 4 }, party: { zephyra: true, aquoris: true } });
  assert.deepEqual(new GameSaveStore(storage).load(), valid);
});

test('coordinates and health are clamped', () => {
  assert.deepEqual(validateSave({ ...valid, player: { x: 90, z: -90, hp: 120 } }).player,
    { x: 38, z: -38, hp: 100 });
});

test('invalid and corrupt saves are ignored', () => {
  const storage = new MemoryStorage();
  storage.value = '{bad';
  assert.equal(new GameSaveStore(storage).load(), null);
  assert.equal(validateSave({ version: 9 }), null);
});
"""
    (root / "tests/game-save.test.mjs").write_text(save_test, encoding="utf-8")

    vitals_test = """import test from 'node:test';
import assert from 'node:assert/strict';
import { PlayerVitals } from '../src/gameplay/PlayerVitals.ts';

test('player health clamps damage and healing', () => {
  const vitals = new PlayerVitals(100, 70);
  assert.equal(vitals.damage(25), 25);
  assert.equal(vitals.currentHp, 45);
  assert.equal(vitals.heal(90), 55);
  assert.equal(vitals.currentHp, 100);
});

test('player cannot be healed after reaching zero', () => {
  const vitals = new PlayerVitals();
  vitals.damage(100);
  assert.equal(vitals.isAlive, false);
  assert.equal(vitals.heal(20), 0);
});
"""
    (root / "tests/player-vitals.test.mjs").write_text(vitals_test, encoding="utf-8")
    changes.append("Updated project, save-migration and player-health regression tests")

    # Keep old creature briefs only as historical design notes.
    archive = root / "docs/archive/legacy-creature-prototypes"
    archive.mkdir(parents=True, exist_ok=True)
    for name in ("AQUORIS_DESIGN_BRIEF.md", "PYROCLAW_DESIGN_BRIEF.md", "AQUORIS_GAMEPLAY_INTEGRATION.md"):
        old = root / "docs/design" / name
        if old.exists():
            shutil.move(str(old), str(archive / name))
    (archive / "README.md").write_text(
        "Aquoris and Pyroclaw are retired prototypes. Their old design notes are kept here only for historical reference. "
        "No legacy creature model, ability, or runtime is shipped in Foundation 0.8. Future creatures will be created from scratch to the new quality bar.\n",
        encoding="utf-8",
    )

    readme = root / "README_TR.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        text = re.sub(r"(?im)^.*(?:Aquoris|Pyroclaw|destek savaşı|üç yaratık).*$", "", text)
        readme.write_text(
            "# CREATURE CLASH: WILDHAVEN — Foundation 0.8\\n\\n"
            "Bu sürümde Zephyra V7, oyundaki tek aktif yaratıktır. Aquoris, Pyroclaw ve Taş Muhafızı eğitim hedefi "
            "oynanabilir sürümden kaldırılmıştır. Eski tasarım notları yalnızca arşivde tutulur.\\n\\n"
            "Oyuncu, Wildhaven dünyası, üçüncü şahıs kamera, mobil joystick, masaüstü klavye kontrolleri, koşu, "
            "grafik profilleri, kayıt sistemi ve Zephyra yoldaşlığı korunmuştur. Yeni yaratıklar yeni konsept, model, "
            "doku, iskelet, animasyon, performans LOD'ları ve oynanış entegrasyonuyla sıfırdan üretilecektir.\\n",
            encoding="utf-8",
        )

    # Append a durable project note once.
    status = root / "docs/STATUS.md"
    if status.exists():
        current = status.read_text(encoding="utf-8")
        marker = "## Single-creature reset"
        if marker not in current:
            with status.open("a", encoding="utf-8") as handle:
                handle.write(
                    "\\n\\n## Single-creature reset\\n\\n"
                    "- Zephyra V7 is the only active creature in the playable build.\\n"
                    "- Aquoris, Pyroclaw and the Stone Guardian training placeholder are removed from runtime and published assets.\\n"
                    "- The player, world exploration, controls, graphics profiles and save system remain.\\n"
                    "- Future creatures will be built from scratch to the new quality bar.\\n"
                )

    for base in (root / "assets/creatures", root / "public/assets/creatures"):
        folders = sorted(item.name for item in base.iterdir() if item.is_dir())
        if folders != ["zephyra"]:
            raise RuntimeError("Expected Zephyra to be the only creature asset directory at " + str(base))
    game = (root / "src/app/GameApp.ts").read_text(encoding="utf-8")
    if any(term in game for term in ("Aquoris", "aquoris", "Pyroclaw", "TrainingSentinel")):
        raise RuntimeError("Legacy creature reference remains in the main game runtime")
    return changes


if __name__ == "__main__":
    import sys
    for item in prune_legacy_creatures(Path(sys.argv[1])):
        print("[legacy-cleanup]", item)
