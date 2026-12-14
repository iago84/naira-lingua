# LING-103 — Quota handling and concurrent-write protection

## Scope

This increment protects progress from two additional failure modes without changing the persistence backend.

## Behavior

- Before each write, the store compares the persisted raw value with the value observed by its latest read. If another tab changed the data in the read/write window, the store raises `StorageConflictError` rather than silently overwriting that update.
- A browser quota failure raises `StorageQuotaError` and keeps the attempted state in memory as a pending export.
- `exportData()` exports the pending state when one exists, so the latest attempted progress can be downloaded even when localStorage refuses the write.
- Further mutations are blocked while a pending write exists. The caller must export it or explicitly call `discardPendingWrite()`.
- Diagnostics expose a boolean `pendingWrite` flag, never the learning content.

## API additions

- `StorageConflictError`
- `StorageQuotaError`
- `hasPendingWrite()`
- `discardPendingWrite()`

## Important limitations

- localStorage has no atomic compare-and-swap operation. The read-before-write guard detects a conflict that occurs between the store's read and its pre-write check, but cannot provide a fully transactional multi-tab lock. A Web Locks-based asynchronous API or IndexedDB transaction is a future architectural option.
- The pending write exists only in the current page's memory. The user must export it before closing or reloading the tab.
- This increment does not yet add a settings screen or automatic file download. The API is available for the next UI increment.
- It does not estimate browser quota; the byte metric remains the serialized progress payload size.
