function getStorageManager(navigatorLike = globalThis.navigator) {
  return navigatorLike?.storage;
}

export async function estimateStorage({ storageManager = getStorageManager() } = {}) {
  if (typeof storageManager?.estimate !== "function") {
    return { supported: false, available: false, usage: null, quota: null, remaining: null };
  }
  try {
    const estimate = await storageManager.estimate();
    const usage = Number.isFinite(estimate?.usage) && estimate.usage >= 0 ? estimate.usage : null;
    const quota = Number.isFinite(estimate?.quota) && estimate.quota >= 0 ? estimate.quota : null;
    return {
      supported: true,
      available: usage !== null || quota !== null,
      usage,
      quota,
      remaining: usage !== null && quota !== null ? Math.max(0, quota - usage) : null,
    };
  } catch (error) {
    return {
      supported: true,
      available: false,
      usage: null,
      quota: null,
      remaining: null,
      error: error?.message || String(error),
    };
  }
}

export async function requestStoragePersistence({ storageManager = getStorageManager() } = {}) {
  if (typeof storageManager?.persist !== "function") {
    return { supported: false, persisted: false };
  }
  try {
    return { supported: true, persisted: Boolean(await storageManager.persist()) };
  } catch (error) {
    return { supported: true, persisted: false, error: error?.message || String(error) };
  }
}
