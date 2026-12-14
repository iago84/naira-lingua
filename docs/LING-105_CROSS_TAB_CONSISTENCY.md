# LING-105 — Cross-tab consistency

## Goal

Make progress changes made in another browser tab visible and recoverable without silently overwriting either tab's state.

This increment builds on LING-102/103/104. It does not claim that localStorage provides transactions or atomic compare-and-swap.

## Store behavior

- Each store instance captures the serialized progress key as `baselineRaw` when it reads.
- A write compares the current serialized key with that baseline and raises `StorageConflictError` when they differ.
- Relevant browser `storage` events mark the store stale; stale stores refuse writes until explicit refresh.
- `subscribeExternalChanges(callback)` is opt-in and returns an unsubscribe function.
- `hasExternalChanges()` and `getStorageStatus().externalChange` expose stale-state metadata.
- `refreshFromStorage()` reloads and validates persisted progress, refusing while a quota-failed pending write or corrupt state exists.
- `dispose()` removes listeners and callbacks.
- A quota-failed write remains in a page-local pending buffer and must be exported or explicitly discarded.

## Data-management UI

The Data and Storage view subscribes while mounted and removes its subscription when the app navigates away.

When another tab changes progress, the view:
1. Displays a prominent warning that the local view is stale.
2. Exposes an explicit **Update data from another tab** action.
3. Keeps the refresh action disabled when a local pending write exists.
4. Explains that the pending write must first be exported or explicitly discarded.
5. Refreshes from storage only after the user requests it.

The UI does not auto-merge progress and does not transmit learning content through event notifications.

## Concurrency limits

The pre-write comparison narrows the lost-update window but cannot close the race between the check and `setItem`. localStorage does not provide atomic compare-and-swap or transactions. This design must not be described as transactional.

BroadcastChannel, navigator.locks, automatic merging, IndexedDB migration, and server synchronization remain out of scope until separately justified and tested. Native storage events are the baseline.

## Tests

- Deterministic store tests cover stale detection, explicit refresh, pending-write protection, unrelated events, and listener cleanup.
- Data-management rendering tests cover the external-change warning, refresh action, pending-write disabled state, and normal state.
- Full CI remains the acceptance gate.
- Manual browser verification with two real tabs remains recommended: write in tab A, observe warning in tab B, refresh, then verify subsequent writes.

## Acceptance

- Full JavaScript, Python, browser accessibility, Lighthouse, and corpus CI checks pass.
- No automatic overwrite or merge occurs on an external change.
- View subscriptions are disposed on navigation.
- The remaining localStorage race is documented.
