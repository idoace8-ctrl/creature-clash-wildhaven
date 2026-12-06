import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(here, '..');
const assetDir = path.join(projectRoot, 'assets/creatures/zephyra');
const canonicalPath = path.join(assetDir, 'zephyra_blockout.glb');
const pcPath = path.join(assetDir, 'zephyra_pc.glb');
const publicPath = path.join(projectRoot, 'public/assets/creatures/zephyra/zephyra_blockout.glb');
const publicPcPath = path.join(projectRoot, 'public/assets/creatures/zephyra/zephyra_pc.glb');

function readGlb(filePath) {
  const bytes = fs.readFileSync(filePath);
  assert.equal(bytes.toString('ascii', 0, 4), 'glTF', 'GLB magic header');
  assert.equal(bytes.readUInt32LE(4), 2, 'glTF binary version 2');
  assert.equal(bytes.readUInt32LE(8), bytes.length, 'header length matches file size');
  const jsonLength = bytes.readUInt32LE(12);
  assert.equal(bytes.toString('ascii', 16, 20), 'JSON', 'first chunk is JSON');
  const jsonEnd = 20 + jsonLength;
  const document = JSON.parse(bytes.toString('utf8', 20, jsonEnd).trim());
  const binLength = bytes.readUInt32LE(jsonEnd);
  assert.equal(bytes.toString('ascii', jsonEnd + 4, jsonEnd + 8), 'BIN\\0', 'second chunk is BIN');
  assert.equal(jsonEnd + 8 + binLength, bytes.length, 'binary chunk ends at file boundary');
  return { bytes, document, binLength };
}

function triangleCount(document) {
  let count = 0;
  for (const mesh of document.meshes ?? []) {
    for (const primitive of mesh.primitives ?? []) {
      if ((primitive.mode ?? 4) === 4 && primitive.indices !== undefined) {
        count += document.accessors[primitive.indices].count / 3;
      }
    }
  }
  return count;
}

for (const [label, filePath] of [['Mobile', canonicalPath], ['PC', pcPath]]) {
  test(`${label} Zephyra is a valid, self-contained glTF 2.0 binary`, () => {
    const { bytes, document, binLength } = readGlb(filePath);
    assert.ok(bytes.length > 100_000);
    assert.equal(document.asset.version, '2.0');
    assert.equal(document.buffers.length, 1);
    assert.ok(document.buffers[0].byteLength <= binLength);
    assert.equal(document.scenes.length, 1);
    assert.equal(document.scenes[0].nodes.length, 1);
    const root = document.nodes[document.scenes[0].nodes[0]];
    assert.equal(root.name, 'Zephyra_Rig');
    assert.equal(document.extras?.wildhavenRuntimeContract, 'zephyra-v1');
  });
}

test('both LODs retain the authored rig, three articulated tails, two wings and skin weights', () => {
  for (const filePath of [canonicalPath, pcPath]) {
    const { document } = readGlb(filePath);
    const nodeIndex = new Map(document.nodes.map((node, index) => [node.name, index]));
    const requiredNodes = [
      'Zephyra_Rig', 'Armature', 'hips', 'spine0', 'spine1', 'neck', 'head',
      'earL', 'earR', 'thighL0', 'thighR0',
      'Zephyra_Tail_L_Base', 'Zephyra_Tail_L_Mid', 'Zephyra_Tail_L_Tip',
      'Zephyra_Tail_Center_Base', 'Zephyra_Tail_Center_Mid', 'Zephyra_Tail_Center_Tip',
      'Zephyra_Tail_R_Base', 'Zephyra_Tail_R_Mid', 'Zephyra_Tail_R_Tip',
      'Zephyra_Glider_L_Base', 'Zephyra_Glider_L_Mid', 'Zephyra_Glider_L_Tip',
      'Zephyra_Glider_R_Base', 'Zephyra_Glider_R_Mid', 'Zephyra_Glider_R_Tip',
      'toeL0', 'toeR0', 'toeL1', 'toeR1',
    ];
    for (const name of requiredNodes) assert.ok(nodeIndex.has(name), `missing node ${name}`);

    assert.ok(document.skins.length >= 1, 'a glTF skin is required');
    const joints = new Set(document.skins[0].joints);
    for (const name of [
      'Zephyra_Tail_L_Base', 'Zephyra_Tail_Center_Base', 'Zephyra_Tail_R_Base',
      'Zephyra_Glider_L_Base', 'Zephyra_Glider_R_Base', 'earL', 'earR',
      'toeL0', 'toeR0', 'toeL1', 'toeR1',
    ]) {
      assert.ok(joints.has(nodeIndex.get(name)), `${name} is not part of the exported skin`);
    }
    const skinnedNodes = document.nodes.filter((node) => node.skin !== undefined);
    assert.ok(skinnedNodes.length >= 12, 'all hero details should remain skinned');
    for (const node of skinnedNodes) {
      assert.ok(node.mesh >= 0 && node.mesh < document.meshes.length);
      assert.ok(node.skin >= 0 && node.skin < document.skins.length);
    }
  }
});

test('both LODs contain the baked fur PBR material maps', () => {
  for (const filePath of [canonicalPath, pcPath]) {
    const { document } = readGlb(filePath);
    const furMaterial = document.materials.find((material) => material.name === 'fox');
    assert.ok(furMaterial, 'the authored fox coat material must remain');
    const pbr = furMaterial.pbrMetallicRoughness;
    assert.ok(pbr.baseColorTexture, 'baked fur albedo texture is missing');
    assert.ok(pbr.metallicRoughnessTexture, 'baked coat roughness map is missing');
    assert.ok(furMaterial.normalTexture, 'baked fur normal map is missing');
    assert.ok(document.images.length >= 3, 'all packed 2K coat maps must be embedded');
  }
});

test('ear panels, fur locks, claws and the faceted crystal are exported as skinned meshes', () => {
  const { document } = readGlb(canonicalPath);
  const nodes = document.nodes.filter((node) => node.skin !== undefined);
  const names = nodes.map((node) => node.name ?? '');
  for (const pattern of [
    /skinned hero fur clumps/i,
    /warm inset inner ears/i,
    /twelve articulated paw claws/i,
    /Heart of the Gale faceted crystal/i,
  ]) {
    assert.ok(names.some((name) => pattern.test(name)), `missing detail mesh matching ${pattern}`);
  }
});

test('Legendary Ascend drives every segment of both articulated wings', () => {
  const { document } = readGlb(canonicalPath);
  const nodeIndex = new Map(document.nodes.map((node, index) => [node.name, index]));
  const ascend = document.animations.find((clip) => clip.name === 'Zephyra_Legendary_Ascend');
  assert.ok(ascend, 'missing Zephyra_Legendary_Ascend');
  const targeted = new Set(ascend.channels.map((channel) => document.nodes[channel.target.node]?.name));
  for (const name of [
    'Zephyra_Glider_L_Base', 'Zephyra_Glider_L_Mid', 'Zephyra_Glider_L_Tip',
    'Zephyra_Glider_R_Base', 'Zephyra_Glider_R_Mid', 'Zephyra_Glider_R_Tip',
  ]) {
    assert.ok(nodeIndex.has(name), `missing wing bone ${name}`);
    assert.ok(targeted.has(name), `Legendary Ascend does not animate ${name}`);
  }
  const wingMeshes = document.nodes.filter((node) => /layered wind-feather wing/.test(node.name ?? ''));
  assert.equal(wingMeshes.length, 2, 'both left and right layered wings must export');
});

test('all runtime clips and all animation channels target valid glTF nodes', () => {
  for (const filePath of [canonicalPath, pcPath]) {
    const { document } = readGlb(filePath);
    const names = document.animations.map((animation) => animation.name);
    for (const name of ['Idle', 'Walk', 'Sprint', 'Glide', 'Bond', 'Zephyra_Legendary_Ascend']) {
      assert.ok(names.includes(name), `missing animation ${name}`);
    }
    for (const animation of document.animations) {
      assert.ok(animation.channels.length > 0, `${animation.name} has no channels`);
      for (const channel of animation.channels) {
        assert.ok(channel.target.node >= 0 && channel.target.node < document.nodes.length);
        assert.ok(['translation', 'rotation', 'scale'].includes(channel.target.path));
        assert.ok(animation.samplers[channel.sampler]);
      }
    }
  }
});

test('mobile LOD is lighter than PC LOD without losing the model root or material maps', () => {
  const mobile = readGlb(canonicalPath);
  const pc = readGlb(pcPath);
  assert.ok(triangleCount(mobile.document) < triangleCount(pc.document));
  assert.ok(mobile.bytes.length <= pc.bytes.length * 1.15, 'mobile LOD should not balloon beyond PC package size');
});

test('buffer views, accessors, node references and skin joints stay in bounds', () => {
  for (const filePath of [canonicalPath, pcPath]) {
    const { document, binLength } = readGlb(filePath);
    for (const view of document.bufferViews) {
      assert.ok(view.byteOffset >= 0);
      assert.ok(view.byteLength > 0);
      assert.ok(view.byteOffset + view.byteLength <= binLength);
    }
    for (const accessor of document.accessors) {
      assert.ok(accessor.bufferView >= 0 && accessor.bufferView < document.bufferViews.length);
      assert.ok(accessor.count > 0);
    }
    for (const node of document.nodes) {
      if (node.mesh !== undefined) assert.ok(node.mesh >= 0 && node.mesh < document.meshes.length);
      for (const child of node.children ?? []) {
        assert.ok(child >= 0 && child < document.nodes.length);
      }
    }
  }
});

test('Vite public directory mirrors both canonical LOD files', () => {
  assert.deepEqual(fs.readFileSync(publicPath), fs.readFileSync(canonicalPath));
  assert.deepEqual(fs.readFileSync(publicPcPath), fs.readFileSync(pcPath));
});
