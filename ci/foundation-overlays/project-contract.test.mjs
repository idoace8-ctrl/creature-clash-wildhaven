import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');

test('HTML includes every runtime UI element and has no duplicate IDs', () => {
  const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map((match) => match[1]);
  assert.equal(new Set(ids).size, ids.length, 'HTML id values must be unique');
  for (const id of [
    'renderCanvas', 'fps-readout', 'pause-button', 'resume-button',
    'joystick-base', 'joystick-knob', 'sprint-button',
    'zephyra-actions', 'zephyra-bond-button', 'zephyra-glide-button',
    'loading-overlay', 'fatal-overlay',
  ]) assert.ok(ids.includes(id), `missing #${id}`);
});

test('Zephyra runtime uses the current Babylon asset loader and packaged GLB', () => {
  const source = fs.readFileSync(path.join(root, 'src/creatures/ZephyraCompanion.ts'), 'utf8');
  assert.ok(source.includes("assets/creatures/zephyra/zephyra_blockout.glb"));
  assert.ok(source.includes("import { LoadAssetContainerAsync } from '@babylonjs/core/Loading/sceneLoader'"));
  assert.ok(source.includes('await LoadAssetContainerAsync(ASSET_URL, scene)'));
  assert.ok(!source.includes('SceneLoader.LoadAssetContainerAsync'));
  assert.ok(fs.existsSync(path.join(root, 'public/assets/creatures/zephyra/zephyra_blockout.glb')));
});

test('Zephyra ability buttons load and toggle distinct wind and bond VFX assets', () => {
  const source = fs.readFileSync(path.join(root, 'src/creatures/ZephyraCompanion.ts'), 'utf8');
  assert.ok(source.includes("assets/world/wind_glide_vfx_v1.glb"));
  assert.ok(source.includes("assets/world/bond_vfx_v1.glb"));
  assert.ok(source.includes("this.showEffect('wind')"));
  assert.ok(source.includes("this.showEffect('bond')"));
  assert.ok(source.includes('effect.root.setEnabled(true)'));
  assert.ok(source.includes('effect.root.setEnabled(false)'));
  assert.ok(fs.existsSync(path.join(root, 'public/assets/world/wind_glide_vfx_v1.glb')));
  assert.ok(fs.existsSync(path.join(root, 'public/assets/world/bond_vfx_v1.glb')));
});

test('package scripts expose build, validation and reproducible Zephyra asset generation', () => {
  const pkg = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8'));
  assert.equal(pkg.version, '0.4.0');
  assert.ok(pkg.scripts.build.includes('vite build'));
  assert.ok(pkg.scripts['validate:offline']);
  assert.ok(pkg.scripts['assets:zephyra']);
});
