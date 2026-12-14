# LING-105 — Cross-tab consistency

## Goal

Make progress changes made in another browser tab visible and recoverable without silently overwriting either tab's state.

This increment builds on LING-102/103/104. It does not claim that localStorage provides transactions or atomic compare-and-swap.

## Current baseline

- Each store instance captures the serialized progress key as `baselineRaw` when it reads.
- A write compares the current serialized key with that baseline and raises `StorageConflictError` when they differ.
- The check narrows the lost-update window but cannot close the race between the check and `setItem`.
- A quota-failed write is held in a page-local pending buffer and must be exported or explicitly discarded.
- The store now exposes an opt-in storage-event subscription, stale-state diagnostics, explicit refresh, and listener disposal. BroadcastChannel is intentionally deferred; native storage events are the baseline.

## Proposed behavior

1. **Observe external changes**
   - Listen for the browser `storage` event for the progress key and recovery key.
   - Use `BroadcastChannel` only as an optional same-origin notification accelerator; the storage event remains the fallback.
   - Never broadcast the learning state itself. Notifications contain only a key/version hint and timestamp.
2. **Mark stale state**
   - A store instance records that its baseline is stale when another context changes the progress key.
   - A stale store refuses writes with `StorageConflictError`; it does not silently adopt remote data or overwrite it.
   - Expose a read-only status flag and the observed external revision/time for the UI.
3. **Explicit user resolution**
   - Provide an explicit refresh operation that reloads the latest persisted state and clears the stale marker only when no local pending write exists.
   - If a pending write exists, keep it exportable and require the user to export or explicitly discard it before refresh.
   - Do not implement automatic merge in this increment: progress semantics differ by field and a naive object merge can corrupt counters, schedules, or lesson answers.
4. **Lifecycle and cleanup**
   - Listener registration must be opt-in or have a documented owner; return a cleanup function.
   - Closing a view or disposing a store must remove listeners and close any BroadcastChannel.
   - Unsupported browser APIs must degrade to storage-event-only behavior, not break the app.
5. **Concurrency limits**
   - Keep the existing pre-write comparison.
   - Treat `navigator.locks`, if evaluated, as an optional cooperative enhancement only; it is not a universal guarantee and must not be required for correctness.
   - Document the remaining race between pre-write check and write. Do not describe this design as transactional.

## Planned API shape

The initial store API now provides:

- `subscribeExternalChanges(callback)` — opt-in subscription to relevant storage events; returns an unsubscribe function.
- `hasExternalChanges()` and `getStorageStatus().externalChange` — stale-state status and metadata.
- `refreshFromStorage()` — reloads and validates persisted progress, refusing while a pending quota write or corrupt state exists.
- `dispose()` — removes listeners and callbacks.

Callbacks must not receive the full learning dataset unless a concrete UI requirement justifies it. Prefer metadata-only notifications.

## Implemented in LING-105.1 / LING-105.2

- Added storage-event observation for the progress and recovery keys (and storage clear events).
- Added stale-state write protection, explicit refresh, pending-write guard, subscription cleanup, and store disposal.
- Added deterministic tests using two store instances and an injected event target.
- BroadcastChannel and UI wiring remain for the next implementation block.

## Test plan

- Two independent store instances sharing one storage adapter: a write by A marks B stale.
- A stale B cannot write and preserves A's persisted state.
- Explicit refresh on B adopts the latest persisted state and permits a subsequent write.
- Refresh is blocked while B has a pending quota-failed write; export remains available.
- Recovery/corruption transitions do not silently clear external-change state.
- Storage events for unrelated keys are ignored.
- Missing `addEventListener`, `BroadcastChannel`, or `navigator.locks` does not break store operation.
- Listener cleanup prevents callbacks after disposal.
- Existing storage resilience, data management, and service-worker tests remain green.

## Out of scope

- IndexedDB migration.
- Automatic merging of progress.
- Server synchronization or account-based cloud storage.
- Claims of atomic multi-tab writes.
- Automatic deletion of pending writes or recovery backups.

## Acceptance gate

- Focused deterministic Node tests for the store and event adapter.
- Full `npm test` and existing Python/CI checks.
- Manual browser verification with two tabs: update in tab A, stale warning in tab B, explicit refresh, and pending-write preservation.
- Update the data-management UI to explain and expose the explicit refresh path only after the store API and tests are stable.
