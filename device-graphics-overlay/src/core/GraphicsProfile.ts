export type DevicePreference = 'auto' | 'mobile' | 'desktop';
export type DeviceClass = 'mobile' | 'desktop';
export type GraphicsTier = 'mobile' | 'desktop-balanced' | 'desktop-high';

export interface DeviceSignals {
  userAgent: string;
  mobileHint: boolean | null;
  coarsePointer: boolean;
  viewportWidth: number;
  devicePixelRatio: number;
  hardwareConcurrency: number | null;
  deviceMemory: number | null;
}

export interface GraphicsProfile {
  preference: DevicePreference;
  deviceClass: DeviceClass;
  tier: GraphicsTier;
  label: string;
  hardwareScalingLevel: number;
  shadowMapSize: number;
  shadowBlurKernel: number;
  cameraMaxZ: number | null;
  extraEnvironmentDetail: boolean;
  extraTreeCount: number;
  extraRockCount: number;
  extraFlowerCount: number;
  extraShrubCount: number;
  effectMultiplier: number;
  maxActiveEffects: number;
  fogDensity: number;
}

export const DEVICE_PROFILE_STORAGE_KEY = 'wildhaven-device-profile';

export function classifyDevice(signals: DeviceSignals): DeviceClass {
  if (signals.mobileHint === true) return 'mobile';
  if (signals.mobileHint === false) return 'desktop';

  const ua = signals.userAgent.toLowerCase();
  if (/(android|iphone|ipod|ipad|iemobile|windows phone|opera mini|mobile|tablet)/.test(ua)) {
    return 'mobile';
  }

  if (signals.coarsePointer && signals.viewportWidth > 0 && signals.viewportWidth <= 900) {
    return 'mobile';
  }
  return 'desktop';
}

export function resolveGraphicsProfile(
  preference: DevicePreference,
  signals: DeviceSignals,
): GraphicsProfile {
  const deviceClass = preference === 'auto' ? classifyDevice(signals) : preference;

  if (deviceClass === 'mobile') {
    // Preserve Foundation 0.8 mobile rendering settings.
    return {
      preference,
      deviceClass,
      tier: 'mobile',
      label: 'Telefon · Dengeli kalite',
      hardwareScalingLevel: Math.min(1.5, Math.max(1, signals.devicePixelRatio / 1.5)),
      shadowMapSize: 1024,
      shadowBlurKernel: 20,
      cameraMaxZ: null,
      extraEnvironmentDetail: false,
      extraTreeCount: 0,
      extraRockCount: 0,
      extraFlowerCount: 18,
      extraShrubCount: 0,
      effectMultiplier: 1,
      maxActiveEffects: 32,
      fogDensity: 0,
    };
  }

  const cores = signals.hardwareConcurrency ?? 0;
  const memory = signals.deviceMemory ?? 0;
  const highEnd = cores >= 8 && memory >= 8;

  if (highEnd) {
    return {
      preference,
      deviceClass,
      tier: 'desktop-high',
      label: 'Bilgisayar · Yüksek kalite',
      hardwareScalingLevel: 0.9,
      shadowMapSize: 3072,
      shadowBlurKernel: 32,
      cameraMaxZ: 360,
      extraEnvironmentDetail: true,
      extraTreeCount: 18,
      extraRockCount: 12,
      extraFlowerCount: 56,
      extraShrubCount: 28,
      effectMultiplier: 1.8,
      maxActiveEffects: 112,
      fogDensity: 0.00135,
    };
  }

  return {
    preference,
    deviceClass,
    tier: 'desktop-balanced',
    label: 'Bilgisayar · Geliştirilmiş kalite',
    hardwareScalingLevel: 1,
    shadowMapSize: 2048,
    shadowBlurKernel: 26,
    cameraMaxZ: 260,
    extraEnvironmentDetail: true,
    extraTreeCount: 10,
    extraRockCount: 7,
    extraFlowerCount: 36,
    extraShrubCount: 16,
    effectMultiplier: 1.4,
    maxActiveEffects: 72,
    fogDensity: 0.0018,
  };
}

export function readDeviceSignals(): DeviceSignals {
  const nav = typeof navigator !== 'undefined'
    ? navigator as Navigator & { deviceMemory?: number; userAgentData?: { mobile?: boolean } }
    : null;
  const browserWindow = typeof window !== 'undefined' ? window : null;
  let coarsePointer = false;
  try {
    coarsePointer = browserWindow?.matchMedia?.('(pointer: coarse)').matches ?? false;
  } catch {
    coarsePointer = false;
  }
  const mobileHint = typeof nav?.userAgentData?.mobile === 'boolean'
    ? nav.userAgentData.mobile
    : null;

  return {
    userAgent: nav?.userAgent ?? '',
    mobileHint,
    coarsePointer,
    viewportWidth: browserWindow?.innerWidth ?? 1280,
    devicePixelRatio: browserWindow?.devicePixelRatio ?? 1,
    hardwareConcurrency: typeof nav?.hardwareConcurrency === 'number' && Number.isFinite(nav.hardwareConcurrency) ? nav.hardwareConcurrency : null,
    deviceMemory: typeof nav?.deviceMemory === 'number' && Number.isFinite(nav.deviceMemory) ? nav.deviceMemory : null,
  };
}

export function getSavedDevicePreference(): DevicePreference {
  try {
    const value = window.localStorage.getItem(DEVICE_PROFILE_STORAGE_KEY);
    return value === 'mobile' || value === 'desktop' ? value : 'auto';
  } catch {
    return 'auto';
  }
}

export function saveDevicePreference(value: DevicePreference): void {
  try {
    window.localStorage.setItem(DEVICE_PROFILE_STORAGE_KEY, value);
  } catch {
    // A blocked storage context still keeps the automatic device profile.
  }
}
