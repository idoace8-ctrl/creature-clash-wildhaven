import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(here, '..');
const assetDir = path.join(projectRoot, 'assets/creatures/zephyra');
const publicDir = path.join(projectRoot, 'public/assets/creatures/zephyra');
const mobilePath = path.join(assetDir, 'zephyra_blockout.glb');
const pcPath = path.join(assetDir, 'zephyra_pc.glb');
const mobilePublicPath = path.join(publicDir, 'zephyra_blockout.glb');
const pcPublicPath = path.join(publicDir, 'zephyra_pc.glb');
const manifestPath = path.join(assetDir, 'zephyra_v7_manifest.json');
const runtimeSourceCandidates = [
  path.resolve(projectRoot, 'src/creatures/ZephyraCompanion.ts'),
  path.resolve(process.cwd(), 'source/CREATURE_CLASH_WILDHAVEN_Foundation_0.8/src/creatures/ZephyraCompanion.ts'),
  path.resolve(here, '../../source/CREATURE_CLASH_WILDHAVEN_Foundation_0.8/src/creatures/ZephyraCompanion.ts'),
  path.resolve(process.cwd(), 'CREATURE_CLASH_WILDHAVEN_Foundation_0.8/src/creatures/ZephyraCompanion.ts'),
  path.resolve(process.cwd(), 'src/creatures/ZephyraCompanion.ts'),
];
const runtimeSourcePath = runtimeSourceCandidates.find((candidate) => fs.existsSync(candidate))
  ?? runtimeSourceCandidates[0];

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

function triangles(document) {
  let count = 0;
  for (const mesh of document.meshes ?? []) {
    for (const primitive of mesh.primitives ?? []) {
      if ((primitive.mode ?? 4) !== 4) continue;
      if (primitive.indices !== undefined) {
        count += document.accessors[primitive.indices].count / 3;
      } else {
        const position = primitive.attributes?.POSITION;
        if (position !== undefined) count += document.accessors[position].count / 3;
      }
    }
  }
  return count;
}

function animationTargets(document, clipName) {
  const clip = document.animations.find((item) => item.name === clipName);
  assert.ok(clip, 'missing animation ' + clipName);
  return new Set(clip.channels.map((channel) => document.nodes[channel.target.node]?.name));
}

function verifyRuntimeGlb(filePath, profileName) {
  const { bytes, document, binLength } = readGlb(filePath);
  assert.ok(bytes.length > 250_000, profileName + ' GLB unexpectedly small');
  assert.equal(document.asset.version, '2.0');
  assert.equal(document.buffers.length, 1);
  assert.ok(document.buffers[0].byteLength <= binLength);
  assert.equal(document.scenes.length, 1);
  assert.equal(document.scenes[0].nodes.length, 1);
  const rootIndex = document.scenes[0].nodes[0];
  assert.equal(document.nodes[rootIndex].name, 'Zephyra_Rig');
  assert.equal(document.extras?.wildhavenRuntimeContract, 'zephyra-v1');

  const nodeIndex = new Map(document.nodes.map((node, index) => [node.name, index]));
  const requiredNodes = [
    'Armature', 'hips', 'spine0', 'spine1', 'neck', 'head', 'chest',
    'earL', 'earR', 'thighL0', 'thighR0', 'thighL1', 'thighR1',
    'toeL0', 'toeR0', 'toeL1', 'toeR1',
    'Zephyra_Tail_L_Base', 'Zephyra_Tail_L_Mid', 'Zephyra_Tail_L_Tip',
    'Zephyra_Tail_Center_Base', 'Zephyra_Tail_Center_Mid', 'Zephyra_Tail_Center_Tip',
    'Zephyra_Tail_R_Base', 'Zephyra_Tail_R_Mid', 'Zephyra_Tail_R_Tip',
    'Zephyra_Glider_L_Base', 'Zephyra_Glider_L_Mid', 'Zephyra_Glider_L_Tip',
    'Zephyra_Glider_R_Base', 'Zephyra_Glider_R_Mid', 'Zephyra_Glider_R_Tip',
  ];
  for (const name of requiredNodes) assert.ok(nodeIndex.has(name), 'missing rig node ' + name);

  assert.ok(document.skins.length >= 1, 'a glTF skin is required');
  const skinJoints = new Set(document.skins[0].joints);
  assert.ok(skinJoints.size >= 40, 'the exported rig is missing deform joints');
  const skinnedNodes = document.nodes.filter((node) => node.skin !== undefined);
  assert.ok(skinnedNodes.length >= 20, 'consolidated fur, wings, tails and signature details must be skinned');
  for (const node of skinnedNodes) {
    assert.ok(node.mesh >= 0 && node.mesh < document.meshes.length);
    assert.ok(node.skin >= 0 && node.skin < document.skins.length);
  }
  for (const name of requiredNodes.slice(8)) {
    const index = nodeIndex.get(name);
    if (index !== undefined) assert.ok(skinJoints.has(index), 'deform node not included in skin: ' + name);
  }

  assert.ok(document.meshes.length >= 20, profileName + ' consolidated HD mesh gate failed');
  assert.ok(document.materials.length >= 12, profileName + ' HD material gate failed');
  assert.ok(document.images.length >= 30, profileName + ' embedded image gate failed');
  for (const image of document.images) {
    assert.ok(image.bufferView !== undefined || String(image.uri ?? '').startsWith('data:'),
      'all texture images must be embedded in GLB');
  }
  for (const material of document.materials) {
    const pbr = material.pbrMetallicRoughness ?? {};
    assert.ok(pbr.baseColorTexture, 'material lacks base-colour texture: ' + material.name);
    assert.ok(pbr.metallicRoughnessTexture, 'material lacks metallic/roughness texture: ' + material.name);
    assert.ok(material.normalTexture, 'material lacks normal texture: ' + material.name);
  }
  for (const mesh of document.meshes) {
    for (const primitive of mesh.primitives ?? []) {
      assert.ok(primitive.attributes?.TEXCOORD_0 !== undefined, 'a mesh primitive is missing UVs');
    }
  }

  const clips = new Set(document.animations.map((clip) => clip.name));
  for (const name of ['Idle', 'Walk', 'Sprint', 'Glide', 'Bond', 'Zephyra_Legendary_Ascend']) {
    assert.ok(clips.has(name), 'missing runtime clip ' + name);
  }
  const sprintTargets = animationTargets(document, 'Sprint');
  for (const bone of ['thighL0', 'thighR0', 'thighL1', 'thighR1']) {
    assert.ok(sprintTargets.has(bone), 'Sprint does not animate ' + bone);
  }
  const ascendTargets = animationTargets(document, 'Zephyra_Legendary_Ascend');
  for (const bone of [
    'Zephyra_Glider_L_Base', 'Zephyra_Glider_L_Mid', 'Zephyra_Glider_L_Tip',
    'Zephyra_Glider_R_Base', 'Zephyra_Glider_R_Mid', 'Zephyra_Glider_R_Tip',
  ]) {
    assert.ok(ascendTargets.has(bone), 'Legendary Ascend does not animate ' + bone);
  }
  for (const clip of document.animations) {
    assert.ok(clip.channels.length > 0, clip.name + ' has no animation channels');
    for (const channel of clip.channels) {
      assert.ok(channel.target.node >= 0 && channel.target.node < document.nodes.length);
      assert.ok(['translation', 'rotation', 'scale'].includes(channel.target.path));
      assert.ok(clip.samplers[channel.sampler]);
    }
  }
  for (const view of document.bufferViews) {
    assert.ok(view.byteOffset >= 0 && view.byteLength > 0);
    assert.ok(view.byteOffset + view.byteLength <= binLength);
  }
  for (const accessor of document.accessors) {
    assert.ok(accessor.bufferView >= 0 && accessor.bufferView < document.bufferViews.length);
    assert.ok(accessor.count > 0);
  }
  return { bytes, document, triangles: triangles(document) };
}

test('V7 mobile GLB passes the complete Foundation HD/PBR/UV/rig contract', () => {
  verifyRuntimeGlb(mobilePath, 'Mobile');
});

test('V7 PC GLB passes the same HD/PBR/UV/rig contract', () => {
  verifyRuntimeGlb(pcPath, 'PC');
});

test('mobile LOD is genuinely lighter while retaining the same animation suite', () => {
  const mobile = verifyRuntimeGlb(mobilePath, 'Mobile');
  const pc = verifyRuntimeGlb(pcPath, 'PC');
  assert.ok(mobile.triangles < pc.triangles, 'mobile LOD must have fewer triangles');
  assert.ok(mobile.bytes.length < pc.bytes.length, 'mobile LOD must be smaller on disk');
  assert.deepEqual(
    mobile.document.animations.map((clip) => clip.name).sort(),
    pc.document.animations.map((clip) => clip.name).sort(),
  );
});

test('both runtime files match the public Vite copies and manifest checksums', () => {
  const mobile = fs.readFileSync(mobilePath);
  const pc = fs.readFileSync(pcPath);
  assert.deepEqual(fs.readFileSync(mobilePublicPath), mobile);
  assert.deepEqual(fs.readFileSync(pcPublicPath), pc);
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  assert.equal(manifest.status, 'passed');
  assert.equal(manifest.runtime_contract, 'zephyra-v1');
  assert.equal(createHash('sha256').update(mobile).digest('hex'), manifest.runtime_glb_sha256);
  assert.equal(createHash('sha256').update(pc).digest('hex'), manifest.runtime_pc_glb_sha256);
  assert.ok(manifest.hd_quality_gate?.pc_passed);
  assert.ok(manifest.hd_quality_gate?.mobile_passed);
  assert.ok(manifest.source_albedo_recovery?.recovered_from_glb_buffer_view);
  assert.ok(manifest.source_albedo_recovery?.pixel_std > 0.06, 'recovered source coat albedo must contain real colour variation');
  assert.equal(manifest.texture_pixel_quality_gate?.status, 'passed');
  assert.ok(manifest.texture_pixel_quality_gate?.checked_materials?.length >= 12);
  for (const entry of manifest.texture_pixel_quality_gate.checked_materials) {
    assert.ok(entry.mean_rgb > 0.008, 'blank/black base-colour map for ' + entry.material);
    assert.ok(entry.pixel_std > 0.0002, 'flat base-colour map for ' + entry.material);
  }
  assert.ok(fs.existsSync(path.join(assetDir, 'ATTRIBUTION.txt')));
});


test('V7.1 still renders each preview with one isolated pose and keeps the authored fox face', () => {
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
  const isolation = manifest.preview_pose_isolation;
  assert.ok(isolation, 'Blender preview isolation report is missing');
  assert.ok(isolation.nla_tracks_muted_during_stills >= 5, 'all authored NLA clips must be muted for each still render');
  assert.equal(isolation.all_nla_tracks_restored_before_export, true, 'animation tracks must be restored before GLB export');
  assert.deepEqual(Object.keys(isolation.poses_by_view).sort(), ['back', 'front', 'legendary', 'portrait', 'side', 'three_quarter']);
  assert.equal(manifest.signature_details?.original_source_eye_texture_preserved, true);
  assert.equal(manifest.signature_details?.duplicate_eye_overlay_meshes, false);
  assert.equal(manifest.signature_details?.duplicate_inner_ear_overlay_meshes, false);
  assert.ok(manifest.fur_geometry?.lock_count >= 100 && manifest.fur_geometry?.lock_count <= 160);
});

test('Foundation Zephyra one-shot animations end from Babylon events, not guessed timers', () => {
  const runtime = fs.readFileSync(runtimeSourcePath, 'utf8');
  assert.ok(runtime.includes('zephyra_pc.glb') && runtime.includes('zephyra_blockout.glb'), 'PC and mobile Zephyra LOD paths are not both selectable');
  assert.ok(runtime.includes('window.matchMedia'), 'desktop hardware profile does not select the PC LOD');
  assert.ok(runtime.includes('playLegendaryAscend(): void'), 'Legendary Ascend is not exposed to the game');
  assert.ok(runtime.includes('next.onAnimationEndObservable.addOnce'), 'one-shot clip must use Babylon animation completion');
  assert.ok(runtime.includes("this.playLoop('Idle', 1)"), 'the companion must return to a valid locomotion loop after a one-shot');
  assert.ok(runtime.includes('if (this.overrideClip) return;'), 'active one-shot animation must not be overwritten by locomotion updates');
  assert.ok(runtime.includes('next.start(false, 1)'), 'one-shot animation must not loop');
  assert.ok(!runtime.includes('overrideRemaining'), 'fixed-duration animation countdown must be removed');
  assert.ok(!runtime.includes('CLIP_SECONDS'), 'hard-coded animation duration table must be removed');
});
