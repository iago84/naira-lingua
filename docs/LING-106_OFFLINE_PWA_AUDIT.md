# LING-106.3 — Offline and PWA audit

## Scope and evidence

This is a static repository audit of the current `main` implementation. It reviews `service-worker.js`, `manifest.webmanifest`, `index.html`, `js/main.js`, `js/data.js`, and the data-management view. It is not a browser/device offline test and does not claim that every offline scenario has been exercised.

## Current implementation

### Service worker

- Cache name is versioned as `naira-lingua-v4`.
- Installation pre-caches the application shell listed in `SHELL` using `cache.addAll(SHELL)`.
- Activation deletes older cache names and claims clients.
- Same-origin GET requests use network-first behavior. Successful non-opaque responses are cached; on network failure the worker tries the exact request in cache.
- Navigation requests have an additional fallback to cached `./index.html`.
- Non-GET and cross-origin requests bypass this handler.

### Application data

`js/data.js` loads the manifest, concepts, language term files, lessons, alphabets and multilingual content through fetch. These JSON resources are not part of the current service-worker `SHELL` list. They can enter the cache only after a successful online request passes through the service worker.

This means offline availability of learning content depends on which resources have already been fetched and cached in that browser profile. A first visit to a language, lesson set, alphabet, or other data file while offline can fail if that exact resource has not previously been cached.

### PWA manifest and secondary pages

- `manifest.webmanifest` declares standalone display, scope, start URL and 192/512 PNG icons plus SVG.
- The service-worker shell includes `index.html`, `studio.html` and the SVG icon.
- `support.html` and its `js/support.js` module are not in the shell list. The support page is therefore not guaranteed offline.
- The PNG icons declared in the manifest are not explicitly pre-cached by the shell. They may be cached after a successful online request, but offline availability is not guaranteed by installation.
- The shell list does not include `service-worker.js` itself; the browser obtains it during registration, but it is not an application resource that must be served by its own fetch handler.

## Findings and priority

### P1 — Learning data is not part of the installation precache

**Impact:** Offline use is opportunistic, not complete. Installing the PWA does not itself guarantee that the manifest and the user's intended language content are cached. If the user goes offline before those files have been fetched, the app may open but fail to populate language selection or learning views.

**Recommendation:** Introduce an explicit, bounded offline-content strategy. At minimum, precache the small manifest and define a deliberate download/cache policy for language packs. Avoid blindly precaching every language dataset if total size is substantial. Expose download status and failures to the user.

### P2 — Secondary support page is not guaranteed offline

**Impact:** `support.html` and `js/support.js` are absent from the shell list. Navigating to the support page offline may fail unless both resources were previously cached.

**Recommendation:** Decide whether the support page is in the offline product scope. If yes, add the page and its module to the shell and test it; if no, document that it requires connectivity.

### P2 — Manifest PNG icons are not guaranteed by the install cache

**Impact:** The manifest declares PNG icon variants that are not in the shell list. Installed-app icon behavior may depend on whether the browser fetched them while online.

**Recommendation:** Add the PNG assets to the install cache if they are intended as supported install icons, and verify all declared icon URLs resolve.

### P2 — Network-first strategy favors freshness over reliable startup

**Impact:** Every same-origin GET is attempted over the network first. Offline fallback works only when the exact request has a cached response (or it is a navigation with the cached index fallback). A slow or unstable connection can delay startup until the fetch rejects.

**Recommendation:** Keep network-first where freshness is important, but consider cache-first for immutable/versioned learning assets and a short network timeout for navigations. Define cache eviction and versioning rules before expanding the cache.

### P3 — Cache lifecycle is coarse-grained

**Impact:** Activation deletes every cache whose name differs from the current single cache name. This is simple, but future separation of shell and language-pack caches would require an explicit allowlist/version policy to avoid deleting valid user-downloaded packs.

**Recommendation:** If language-pack downloads are added, separate shell and content caches and preserve only explicitly supported versions during activation.

## Data integrity boundary

The progress store uses localStorage independently from Cache Storage. Service-worker cache eviction or offline fetch failures must not be treated as progress-data loss. The data-management view provides JSON export/import and recovery controls for local progress; it does not currently provide offline language-pack management.

## Recommended next increment

Implement LING-106.4 as a focused offline-content increment:

1. Add deterministic Playwright coverage for offline navigation after a successful online visit.
2. Add a negative test showing that an uncached data resource is unavailable offline, so the current limitation is explicit.
3. Choose and implement a bounded manifest/language-pack caching policy.
4. Verify cache version upgrades preserve localStorage progress.
5. Test the support-page scope and declared icon assets.

Do not claim full offline support until these browser tests pass with the selected content policy.
