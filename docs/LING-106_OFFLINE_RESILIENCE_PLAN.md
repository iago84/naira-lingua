# LING-106.5 — Offline resilience and package lifecycle

## Objective

Harden the selective language-pack feature before describing NAIRA Lingua as broadly usable offline. This increment is a plan and acceptance contract; implementation must remain split into reviewable changes and must not silently expand the current offline guarantee.

## Baseline

- LING-106.4 is merged to `main` at `d812c5a238bfe3efddcc07bc1f529e4cc290df03`.
- Language packs use Cache Storage namespaces named `naira-lingua-pack-{lang}-v1`.
- A pack currently contains the manifest, concepts, alphabets, one language's terms and lessons.
- Download rollback protects the previous package contents if a fetch or cache write fails.
- The service worker preserves language-pack caches during activation and searches Cache Storage on offline fetch.
- Known gaps: no storage estimate or persistence request, fixed package version, no byte/progress feedback, no full route-level offline matrix, and incomplete shell coverage for secondary resources.

## Work packages

### 1. Storage capacity and persistence (P1)

- Use `navigator.storage.estimate()` when available to display approximate usage and quota before a download.
- Treat estimates as advisory: quota can change and writes can still fail.
- Offer `navigator.storage.persist()` only through a clear user-initiated action or explain why persistence was not granted; do not imply that persistence is guaranteed.
- Distinguish unsupported API, estimate failure, quota/write failure, and successful download in the UI.
- Keep package removal scoped to the selected language. Do not evict user data or other language packs automatically in this increment.

**Acceptance**
- Unit tests cover supported, unsupported, rejected, and malformed estimate responses.
- Browser tests verify that storage information is displayed when supported and that download errors remain actionable.
- A simulated quota/write failure leaves the prior complete package intact and does not report success.

### 2. Package metadata and version lifecycle (P1)

- Replace the hard-coded version assumption with an explicit package metadata record containing schema version, package version, language, resource list, and creation/update timestamp.
- Define how a new version is downloaded and validated before the old version is removed.
- Preserve rollback semantics: a failed update must leave the last known-good package usable.
- Activation cleanup must preserve supported package versions and remove only explicitly obsolete versions under a documented policy.
- Keep progress data in localStorage completely separate from language-pack lifecycle.

**Acceptance**
- Tests cover fresh install, same-version re-download, successful version upgrade, failed upgrade rollback, and obsolete-version cleanup.
- The package status API reports the installed version and whether an update is available without creating an empty cache as a side effect.

### 3. App-shell coverage audit (P2)

- Re-check every resource declared by `manifest.webmanifest` and every secondary page/module against the repository tree.
- Confirm whether `support.html`, `js/support.js`, and declared PNG icons exist and resolve before adding them to the shell.
- Add only verified, required assets to the shell cache.
- Keep optional external support/payment destinations explicitly outside the offline guarantee.
- Add an install/activation test that proves required shell assets are cached and that an activation does not delete language packs.

**Acceptance**
- An automated check validates that every shell URL resolves in the built site.
- Browser tests verify the support-page decision and all declared local icon assets.
- Missing optional resources are documented rather than silently treated as cached.

### 4. Route-level offline behavior (P1)

- Define a route matrix for home, language selection, study, quiz, lessons, alphabet, dictionary, progress, and data management.
- For each route, identify the exact shared and language-specific resources required.
- Test the supported offline workflow after downloading the required language pack(s).
- Test a missing-pack case and show a useful recovery message instead of a generic fetch failure.
- Validate both source and target language combinations; a single downloaded language must not be presented as sufficient for every pair.

**Acceptance**
- Playwright covers the documented supported routes while offline.
- Negative tests verify predictable behavior when a required language pack is absent.
- Documentation names the precise offline-supported workflow and does not claim that every route or language pair works offline unless tested.

### 5. Download UX and observability (P2)

- Add byte progress only if it can be measured reliably from response bodies; otherwise use honest phase-based progress (preparing, downloading file N of M, verifying, complete).
- Display package version, file count, approximate size when known, and last successful download time.
- Prevent duplicate concurrent downloads/removals for the same language.
- Ensure controls remain accessible and status messages are announced to assistive technology.

**Acceptance**
- Tests cover duplicate actions, interrupted downloads, retries, status announcements, and keyboard operation.
- UI never invents percentages or exact sizes when the platform does not provide them.

## Recommended implementation order

1. LING-106.5a: storage estimate, persistence UX, and quota failure tests.
2. LING-106.5b: package metadata/versioning and safe upgrade/rollback.
3. LING-106.5c: shell asset audit and cache lifecycle tests.
4. LING-106.5d: route-level offline matrix and recovery UX.
5. LING-106.5e: download progress/status polish, only after measurement behavior is proven.

Each sub-increment should have its own focused PR, CI run, and documentation update. Merge only when CI is green for the exact PR head SHA.

## Non-goals

- No automatic bulk download of all languages.
- No automatic cache eviction of user-selected language packs.
- No claim of complete offline support across every browser, device, route, or language pair.
- No changes to learning progress persistence or synchronization semantics.

## Definition of done

LING-106.5 is complete only when all five work packages meet their acceptance criteria, the supported offline workflow is documented precisely, and the full CI suite passes on the exact merge candidate.
