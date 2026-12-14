# LING-106.1 — Browser validation of cross-tab progress

## Goal

Verify the implemented localStorage coordination in two real Chromium pages sharing one browser context. This increment adds browser-level evidence on top of the deterministic store tests from LING-105.

## Scenario

1. Open the Data and Storage view in tab B and allow its store to establish a baseline.
2. Write a valid progress payload from tab A under naira-lingua:progress:v1.
3. Assert that tab B receives the browser storage event and renders the stale-state warning.
4. Trigger the explicit refresh action in tab B.
5. Assert that the warning and refresh control disappear and the refreshed status is announced.
6. Write again from tab A and assert that tab B detects the subsequent external change.

The test uses two pages in one Playwright browser context, which gives them the same origin and shared localStorage.

## Boundaries

- This is a Chromium browser integration test, not a manual test across installed browsers/devices.
- It does not claim atomic multi-tab transactions. The existing pre-write check still has a race before setItem.
- It does not introduce BroadcastChannel; native storage events are the platform mechanism under test.
- It does not test pending quota writes, because reliably exhausting browser storage is not deterministic in CI. Those states remain covered by unit tests.

## Acceptance

- The Playwright scenario passes in CI.
- Existing browser accessibility, Lighthouse, JavaScript, Python, and corpus checks remain green.
- No automatic merge or overwrite is introduced.