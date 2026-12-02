import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(here, '..');
const worldDir = path.join(projectRoot, 'public/assets/world');
const manifestPath = path.join(worldDir, 'wildhaven_art_v1_manifest.json');

function readGlb(filePath) {
  const bytes = fs.readFileSync(filePath);
  assert.equal(bytes.toString('ascii', 0, 4), 'glTF', `${path.basename(filePath)} has GLB magic`);
  assert.equal(bytes.readUInt32LE(4), 2, 'GLB version 2');
  assert.equal(bytes.readUInt32LE(8), bytes.length, 'GLB file length');
  const jsonLength = bytes.readUInt32LE(12);
  assert.equal(bytes.toString('ascii', 16, 20), 'JSON', 'GLB JSON chunk');
  return JSON.parse(bytes.toString('utf8', 20, 20 + jsonLength).trim());
}

test('generated Emerald Meadows environment has all required world layers', () => {
  const file = path.join(worldDir, 'emerald_meadows_environment_v1.glb');
  const gltf = readGlb(file);
  const byName = new Map(gltf.nodes.map((node) => [node.name, node]));
  for (const name of [
    'EmeraldMeadows_Terrain', 'Meadow_Main_Path', 'Whispering_River_Entry',
    'Meadow_Tree_Clusters', 'Meadow_Shrub_Clusters', 'Meadow_Grass_Clusters',
    'Wildflower_Patches', 'Meadow_River_And_Path_Stones',
    'Meadow_Crystal_Clusters', 'Forgotten_Observatory_Foreshadow',
  ]) {
    const node = byName.get(name);
    assert.ok(node, `missing environment node ${name}`);
    assert.ok(node.mesh !== undefined, `${name} must contain mesh geometry`);
    assert.ok(gltf.meshes[node.mesh].primitives.length > 0, `${name} must have primitives`);
  }
});

test('world manifest includes deterministic, valid collision circles', () => {
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  assert.equal(manifest.status, 'created');
  assert.ok(Array.isArray(manifest.collision_circles));
  assert.ok(manifest.collision_circles.length >= 20, 'generated trees and rocks need collision data');
  for (const [index, item] of manifest.collision_circles.entries()) {
    assert.ok(Number.isFinite(item.x), `collision ${index} x`);
    assert.ok(Number.isFinite(item.z), `collision ${index} z`);
    assert.ok(Number.isFinite(item.radius) && item.radius > 0, `collision ${index} radius`);
    assert.ok(['tree', 'rock'].includes(item.kind), `collision ${index} kind`);
    const spawnDistance = Math.hypot(item.x, item.z + 2.0);
    if (item.kind === 'tree') {
      assert.ok(spawnDistance >= 9.0, `tree collision ${index} intrudes into the spawn clearing`);
    } else {
      assert.ok(spawnDistance >= 6.5, `rock collision ${index} intrudes into the spawn clearing`);
    }
  }
});

test('wind-glide VFX asset is a separate, loadable mesh kit', () => {
  const gltf = readGlb(path.join(worldDir, 'wind_glide_vfx_v1.glb'));
  assert.ok(gltf.meshes.length >= 1);
  assert.ok(gltf.nodes.some((node) => node.name === 'Wind_Glide_VFX_Kit'));
});

test('bond VFX asset is a separate, loadable mesh kit', () => {
  const gltf = readGlb(path.join(worldDir, 'bond_vfx_v1.glb'));
  assert.ok(gltf.meshes.length >= 1);
  assert.ok(gltf.nodes.some((node) => node.name === 'Bond_VFX_Kit'));
});
