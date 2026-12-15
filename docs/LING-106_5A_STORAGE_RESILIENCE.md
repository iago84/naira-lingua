# LING-106.5a — Storage quota and persistence

## Implemented

- Added `js/storage-resilience.js` with isolated helpers for `navigator.storage.estimate()` and `navigator.storage.persist()`.
- The data-management view displays approximate usage, quota, and remaining capacity when the browser exposes them.
- The UI labels estimates as advisory and does not treat them as a reservation or guarantee.
- Persistent storage is requested only after the user activates the explicit control. The result distinguishes granted, denied, unsupported, and rejected requests.
- Added Node tests for supported and unsupported APIs, partial/malformed estimates, rejected estimates, granted/denied persistence, and rejected persistence requests.
- Added the module to the service-worker application shell.

## Safety boundaries

- No automatic storage-persistence request is made.
- No automatic eviction of language packs or progress data is performed.
- The estimate is not used as a hard preflight gate because package size is not yet measured and browser quota can change between estimate and write.
- A successful persistence request does not guarantee that every future write will succeed.
- Package download rollback remains responsible for preserving the previous package if a Cache Storage write fails.

## Validation scope

The unit tests validate API behavior using deterministic mocks. Browser-level quota exhaustion is not simulated in this increment; that remains a separate integration test requirement. The UI should continue to report the actual download/write error if the browser rejects a cache write.

## Remaining work

- Add deterministic browser coverage for the storage estimate and user-initiated persistence control.
- Simulate Cache Storage write failure and verify the previous complete package remains available.
- Continue with package metadata/versioning, shell coverage, and route-level offline tests under separate increments.
