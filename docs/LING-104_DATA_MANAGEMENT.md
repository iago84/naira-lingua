# LING-104 — Data management and backup UI

## Scope
- Add a dedicated Datos y almacenamiento navigation route.
- Display serialized progress size, storage mode, corruption/recovery flags, pending-write state and last error.
- Download a versioned JSON backup using the store export API.
- Import a JSON backup only after parsing/validation and explicit replacement confirmation.
- Offer recovery or explicit discard for corrupt data; offer explicit discard for quota-pending changes.
- Add a service-worker shell entry and focused rendering tests.

## Safety and data semantics
- Backups are generated locally in the browser; learning content is not sent to a server.
- Import replaces the current progress state. The user must confirm.
- Corrupt recovery data is not overwritten silently.
- Pending quota-failed changes remain exportable until exported or explicitly discarded.
- Displayed byte count measures the serialized progress key only; it is not an estimate of total browser quota.
- Storage mode reflects the store adapter diagnostic mode, not a browser-wide persistence guarantee.

## Known limitations
- The page-local pending-write buffer is lost if the tab is closed or reloaded; export it before leaving the page.
- localStorage conflict detection narrows but cannot eliminate every multi-tab race because localStorage has no atomic compare-and-swap.
- Browser download and file-picker behavior depends on browser permissions and support.

## Validation
- npm test and the repository CI workflow are the acceptance gate.
- Manual browser checks should cover export, import confirmation/cancel, corrupted-state recovery/discard, pending-write export/discard, and offline navigation.
