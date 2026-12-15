# LING-106.4 — Selective offline language packs

## Implemented behavior

The data-management screen now includes an offline-content section with a language selector, download action, availability status, and removal action.

Each selected language is stored in its own Cache Storage namespace:

`naira-lingua-pack-{lang}-v1`

A package contains:
- `data/manifest.json`
- `data/concepts.json`
- `data/alphabets.json`
- `data/terms.{lang}.json`
- `data/lessons.{lang}.json`

The language-specific vocabulary and lesson files determine whether the package is reported as fully available. Shared resources are downloaded with the package and kept in its isolated cache.

## Service-worker behavior

- The service worker preserves language-pack caches during shell activation.
- Requests for learning data are no longer opportunistically copied into the general shell cache.
- When a learning-data request fails, the worker searches Cache Storage for a matching resource, including a downloaded language pack.
- The general shell cache is cleaned of old `/data/` entries during activation so that removing a language pack does not leave a second hidden copy in the shell cache.
- Shell assets continue using network-first behavior and the existing offline navigation fallback.

## Safety and failure handling

- Language codes are validated before constructing file paths or cache names.
- A download fetches and validates each response before storing it.
- If any file fails, the operation restores previous cached responses for that package, or deletes newly created entries. This avoids leaving a partially replaced package.
- Removing a language deletes only that language's dedicated cache.
- Progress remains in localStorage and is not modified by package download, update, or removal.

## Browser validation

The Playwright test `e2e/offline-packs.spec.js` covers:
1. Opening data management and waiting for service-worker control.
2. Downloading the English package.
3. Verifying language and shared files exist in the dedicated cache.
4. Disabling network access and fetching the cached English vocabulary through the service worker.
5. Removing the package and verifying its dedicated cache is gone.

The test does not claim that every route or all 19 language packs have been manually tested on physical devices. It also does not yet expose byte-size estimates, download progress, automatic update scheduling, or quota-aware eviction.

## Known limitations / next work

- Browser quota can still reject a package write; the UI reports the error, but there is no storage estimate or quota preflight yet.
- Package version is currently `v1`; future schema/content changes should use an explicit package version and migration policy.
- There is no bulk download. Users choose one language at a time.
- The app shell's manifest and general assets are still separate from the language pack lifecycle.

## Acceptance

LING-106.4 is accepted when CI passes the Playwright offline test, existing storage and multi-tab tests, accessibility checks, Lighthouse CI, and corpus validation. Do not describe the whole application as fully offline until route-level offline coverage and cache quota behavior have also been validated.
