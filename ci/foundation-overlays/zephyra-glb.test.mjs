import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(here, '..');
const canonicalPath = path.join(projectRoot, 'assets/creatures/zephyra/zephyra_blockout.glb');
const publicPath = path.join(projectRoot, 'public/assets/creatures/zephyra/zephyra_blockout.glb');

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
  assert.equal(bytes.toString('ascii', jsonEnd + 4, jsonEnd + 8), 'BIN\0', 'second chunk is BIN');
  assert.equal(jsonEnd + 8 + binLength, bytes.length, 'binary chunk ends at file boundary');
  return { bytes, document, binLength };
}

test('Zephyra is a valid, self-contained glTF 2.0 binary', () => {
  const { bytes, document, binLength } = readGlb(canonicalPath);
  assert.ok(bytes.length > 100_000);
  assert.equal(document.asset.version, '2.0');
  assert.equal(document.buffers.length, 1);
  assert.ok(document.buffers[0].byteLength <= binLength);
  assert.equal(document.scenes.length, 1);
});

test('Zephyra V5 exposes one Babylon root, its authored rig and truly skinned meshes', () => {
  const { document } = readGlb(canonicalPath);
  const nodeNames = new Set(document.nodes.map((node) => node.name));
  const requiredNodes = [
    'Zephyra_Rig', 'Armature', 'hips', 'spine0', 'spine1', 'neck', 'head',
    'earL', 'earR', 'thighL0', 'thighR0',
    'Zephyra_Tail_L_Base', 'Zephyra_Tail_L_Mid', 'Zephyra_Tail_L_Tip',
    'Zephyra_Tail_Center_Base', 'Zephyra_Tail_Center_Mid', 'Zephyra_Tail_Center_Tip',
    'Zephyra_Tail_R_Base', 'Zephyra_Tail_R_Mid', 'Zephyra_Tail_R_Tip',
    'Zephyra_Glider_L_Base', 'Zephyra_Glider_L_Mid', 'Zephyra_Glider_L_Tip',
    'Zephyra_Glider_R_Base', 'Zephyra_Glider_R_Mid', 'Zephyra_Glider_R_Tip',
  ];
  for (const name of requiredNodes) assert.ok(nodeNames.has(name), `missing node ${name}`);

  assert.equal(document.scenes[0].nodes.length, 1);
  const sceneRoot = document.nodes[document.scenes[0].nodes[0]];
  assert.equal(sceneRoot.name, 'Zephyra_Rig');
  assert.ok(sceneRoot.children.includes(nodeNames.has('Armature') ? document.nodes.findIndex((node) => node.name === 'Armature') : -1));
  assert.equal(document.extras?.wildhavenRuntimeContract, 'zephyra-v1');

  assert.ok(document.skins.length >= 1, 'a glTF skin is required');
  const skinnedNodes = document.nodes.filter((node) => node.skin !== undefined);
  assert.ok(skinnedNodes.length >= 10, 'mesh nodes must reference a real skin');
  for (const node of skinnedNodes) {
    assert.ok(node.mesh >= 0 && node.mesh < document.meshes.length);
    assert.ok(node.skin >= 0 && node.skin < document.skins.length);
  }
  const skin = document.skins[0];
  assert.ok(skin.joints.length >= 10, 'the skin should include deform bones');
  for (const joint of skin.joints) {
    assert.ok(joint >= 0 && joint < document.nodes.length, 'skin joint index is valid');
  }
});

test('the Legendary Ascend clip drives the full articulated wind-feather wings', () => {
  const { document } = readGlb(canonicalPath);
  const nodeIndex = new Map(document.nodes.map((node, index) => [node.name, index]));
  const skinJointIndices = new Set(document.skins[0].joints);
  for (const name of [
    'Zephyra_Glider_L_Base', 'Zephyra_Glider_L_Mid', 'Zephyra_Glider_L_Tip',
    'Zephyra_Glider_R_Base', 'Zephyra_Glider_R_Mid', 'Zephyra_Glider_R_Tip',
  ]) {
    assert.ok(nodeIndex.has(name), `missing articulated wing bone ${name}`);
    assert.ok(skinJointIndices.has(nodeIndex.get(name)), `${name} is not part of the exported skin`);
  }
  const wingMeshes = document.nodes.filter((node) =>
    /layered wind-feather wing/.test(node.name ?? '')
  );
  assert.equal(wingMeshes.length, 2, 'both left and right layered wings must export');
  const ascend = document.animations.find((clip) => clip.name === 'Zephyra_Legendary_Ascend');
  assert.ok(ascend, 'missing Zephyra_Legendary_Ascend');
  const targeted = new Set(ascend.channels.map((channel) => document.nodes[channel.target.node]?.name));
  for (const name of [
    'Zephyra_Glider_L_Base', 'Zephyra_Glider_L_Mid', 'Zephyra_Glider_L_Tip',
    'Zephyra_Glider_R_Base', 'Zephyra_Glider_R_Mid', 'Zephyra_Glider_R_Tip',
  ]) assert.ok(targeted.has(name), `Legendary Ascend does not animate ${name}`);
});

test('all five Babylon runtime clips target valid nodes and channels', () => {
  const { document } = readGlb(canonicalPath);
  const names = document.animations.map((animation) => animation.name);
  for (const name of ['Idle', 'Walk', 'Sprint', 'Glide', 'Bond']) {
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
});

test('all GLB buffer views, accessors and node references stay in bounds', () => {
  const { document, binLength } = readGlb(canonicalPath);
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
});

test('the model served by Vite public directory matches the canonical GLB', () => {
  assert.deepEqual(fs.readFileSync(publicPath), fs.readFileSync(canonicalPath));
});
