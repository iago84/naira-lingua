# LING-106.2 — BroadcastChannel decision record

## Decision

Do not add `BroadcastChannel` to the current progress-storage implementation.

The application persists its shared progress in the `naira-lingua:progress:v1` localStorage key. The store already listens for native `storage` events, marks its in-memory view as externally changed, blocks writes while that view is stale, and exposes an explicit refresh operation. The LING-106.1 Playwright test verifies this flow across two same-origin browser pages.

For this use case, `storage` events provide the required notification: another document sharing the same storage area is informed when the persisted value changes. The persisted localStorage value remains the source of truth; the event is a signal to refresh, not a transport for a second copy of application state.

Adding BroadcastChannel now would create a second notification path without a demonstrated product requirement. It would add lifecycle, duplicate-notification, ordering, and test surface while not removing the need to reconcile against persisted storage.

## Current guarantees and limits

- Cross-document changes to the progress key are detected through the browser's native `storage` event.
- A stale store refuses to save until the user explicitly refreshes it.
- Pending quota-failed writes must be exported or discarded before refreshing.
- The pre-write comparison is a best-effort conflict check, not an atomic compare-and-swap. A race can still occur between reading the current value and writing it.
- This coordination applies to documents sharing the same origin and localStorage area; it is not cross-device or cross-browser-profile synchronization.
- The event listener is removed when the store is disposed or its final subscriber unsubscribes.

## Reconsider BroadcastChannel if

Reopen this decision only when a concrete requirement needs one or more of the following:

1. Low-latency transient messages that do not correspond to a persisted localStorage change.
2. Coordination of multiple same-origin application contexts where localStorage is not the shared persistence layer.
3. A documented need to notify contexts about non-persistent runtime state.
4. Measured evidence that the current storage-event approach is insufficient.

If introduced later, BroadcastChannel must remain an optimization/notification mechanism, not a replacement for validation against persisted state. The implementation must define duplicate-event handling, message versioning, channel lifecycle, and tests for contexts that do not support the API.

## Validation

- LING-106.1 adds a Chromium Playwright integration test using two pages in one browser context.
- The test verifies detection, explicit refresh, warning dismissal, and a subsequent external update.
- This decision record does not claim manual coverage across all browsers or devices.
- Existing unit and CI checks remain the acceptance gate for future storage changes.

## Outcome

LING-106.2 is closed as **not required at this stage**. Keep the implementation smaller and retain the native storage-event design until a measurable requirement justifies another coordination channel.
