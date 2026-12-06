import test from 'node:test';
import assert from 'node:assert/strict';
import {
  classifyDevice,
  resolveGraphicsProfile,
} from '../src/core/GraphicsProfile.ts';

const base = {
  userAgent: '',
  mobileHint: null,
  coarsePointer: false,
  viewportWidth: 1280,
  devicePixelRatio: 1,
  hardwareConcurrency: null,
  deviceMemory: null,
};

test('automatic device detection recognises mobile browsers', () => {
  assert.equal(classifyDevice({ ...base, userAgent: 'Mozilla/5.0 (Linux; Android 15) Mobile' }), 'mobile');
  assert.equal(classifyDevice({ ...base, userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)' }), 'mobile');
  assert.equal(classifyDevice({ ...base, mobileHint: true, userAgent: 'Mozilla/5.0' }), 'mobile');
});

test('automatic detection treats desktop browsers as computers', () => {
  assert.equal(classifyDevice({ ...base, userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' }), 'desktop');
  assert.equal(classifyDevice({ ...base, coarsePointer: true, viewportWidth: 1920 }), 'desktop');
});

test('narrow coarse-pointer tablets use the protected mobile profile', () => {
  assert.equal(classifyDevice({ ...base, coarsePointer: true, viewportWidth: 820 }), 'mobile');
});

test('manual preference overrides detected hardware class', () => {
  const phoneSignals = { ...base, userAgent: 'Android Mobile', mobileHint: true };
  assert.equal(resolveGraphicsProfile('desktop', phoneSignals).deviceClass, 'desktop');
  assert.equal(resolveGraphicsProfile('mobile', { ...base, viewportWidth: 1920 }).deviceClass, 'mobile');
});

test('mobile profile preserves Foundation 0.8 rendering budget', () => {
  const profile = resolveGraphicsProfile('auto', {
    ...base, mobileHint: true, devicePixelRatio: 2.4,
  });
  assert.equal(profile.tier, 'mobile');
  assert.equal(profile.shadowMapSize, 1024);
  assert.equal(profile.shadowBlurKernel, 20);
  assert.equal(profile.extraEnvironmentDetail, false);
  assert.equal(profile.extraFlowerCount, 18);
  assert.equal(profile.effectMultiplier, 1);
  assert.equal(profile.hardwareScalingLevel, 1.5);
  assert.equal(profile.cameraMaxZ, null);
});

test('desktop balanced profile has more visual detail than mobile', () => {
  const mobile = resolveGraphicsProfile('mobile', base);
  const desktop = resolveGraphicsProfile('desktop', base);
  assert.equal(desktop.tier, 'desktop-balanced');
  assert.ok(desktop.shadowMapSize > mobile.shadowMapSize);
  assert.ok(desktop.extraFlowerCount > mobile.extraFlowerCount);
  assert.ok(desktop.extraTreeCount > 0);
  assert.ok(desktop.effectMultiplier > mobile.effectMultiplier);
  assert.ok(desktop.cameraMaxZ > 0);
});

test('high-end desktop profile increases world detail and effects again', () => {
  const profile = resolveGraphicsProfile('auto', {
    ...base, hardwareConcurrency: 12, deviceMemory: 16,
  });
  assert.equal(profile.tier, 'desktop-high');
  assert.ok(profile.shadowMapSize >= 3072);
  assert.ok(profile.extraTreeCount > 10);
  assert.ok(profile.extraShrubCount > 0);
  assert.ok(profile.effectMultiplier > 1.4);
});
