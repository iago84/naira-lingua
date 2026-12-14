# LING-102 — Resilient local storage

## Implemented

- Theme preference reads/writes now go through the store adapter; application startup no longer accesses localStorage directly for the theme.
- Store reads distinguish malformed/corrupt state from an empty state.
- Corrupt raw JSON is copied to a recovery key when possible; writes are blocked until the user explicitly recovers, imports or discards the damaged state.
- Added validated JSON export/import with a versioned envelope.
- Added storage diagnostics (serialized byte count, character count, corruption flag, recovery availability and last error); metrics never return learning content.
- Added safe cloning fallback for environments without structuredClone.

## API

- getTheme() / setTheme(theme)
- exportData() / importData(serialized)
- recoverData() / discardCorruptedData()
- getStorageMetrics() / getStorageStatus()
- StorageRecoveryError

## Safety behavior

A parse/shape error does not silently overwrite the previous payload. The raw value is preserved under `naira-lingua:progress:v1:recovery` when storage permits. Normal mutations throw `StorageRecoveryError` until an explicit recovery action. If browser storage is blocked, defaultStorage() selects its in-memory fallback; theme reads are also protected.

## Known limitations

- No user-facing settings/import screen yet; this increment establishes the store API and tests.
- Cross-tab write coordination and quota-exceeded recovery need dedicated handling.
- Byte count measures serialized progress JSON, not browser quota or total origin storage.
- Export files contain learning progress and must be treated as private user data.
- IndexedDB remains deferred pending measurements.
