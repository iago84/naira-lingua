# Data loading audit — Naira·Lingua

## Findings from the production runtime

The app already follows a demand-loading model for its primary learning flows:

- The landing page loads the small manifest only.
- Study and quiz load the shared concepts plus the selected source and target term packs.
- Lesson listing loads the selected target-language lesson pack; an individual lesson then loads the two active term packs.
- Alphabet pages load the alphabet catalogue on demand.
- The dictionary was the exception: it requested every language term pack at once when opened.

The repository also contains `data/multilingual-content.json` (14,543,426 bytes in the audited main tree). The runtime data adapter exposes a `loadMultilingualContent()` method, but the inspected application entry point and view flows do not call it. Treat this as a legacy/compatibility artifact until a repository-wide build-tool audit proves whether external scripts consume it. Do not delete it in this change.

## Implemented change in this increment

The dictionary now starts with the user's active source/target pair and exposes a collapsible language selector. Additional term packs are fetched only when the user selects them. Unselected packs are removed from the dictionary view's in-memory map; the shared data source still deduplicates requests for packs already fetched during the current app session.

The current data inventory puts ordinary full term packs around 0.6–0.68 MB each. Starting with two packs therefore avoids the former eager request of all available language packs. Actual transfer size depends on HTTP compression and cache state; measure in browser/network reports rather than treating source file bytes as transfer bytes.

## PWA and caching

The existing Service Worker uses network-first and caches successful same-origin GET responses. Consequently, term packs are cached when actually requested, rather than all being preloaded during installation. This increment does not change the cache strategy or content versioning.

## Integrity and compatibility guardrails

- No generated corpus, term, lesson, alphabet, manifest or multilingual-content data is modified.
- Existing concept IDs and linguistic values are untouched.
- The dictionary still supports viewing multiple languages simultaneously.
- A user can select any available language pack.
- At least one language must remain selected.
- Tests cover the language selector rendering; full CI remains the release gate.

## Deferred work

1. Inspect all build scripts and downstream consumers before retiring the legacy multilingual aggregate.
2. Consider a server-generated per-domain or per-concept search index only if dictionary profiling shows filtering/rendering CPU cost is material.
3. Validate compression and cache headers on the deployed GitHub Pages host.
4. Run real-device Lighthouse and field Core Web Vitals after deployment.
