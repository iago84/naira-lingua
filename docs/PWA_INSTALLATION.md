# PWA installation and offline use

NAIRA LINGUA is a Progressive Web App (PWA). It already includes a web app manifest, application icons and a service worker; the application shell is cached for offline use after the first successful visit.

## Install

- **Android / Chromium browsers:** use the visible **Install app** button. When the browser exposes the native installation prompt, the button opens it. Otherwise, open the browser menu and choose **Install app** or **Add to Home screen**.
- **iPhone / iPad:** open NAIRA LINGUA in Safari, tap **Share**, then **Add to Home Screen**. iOS does not expose the same `beforeinstallprompt` event as Chromium, so the button displays these instructions instead of a native prompt.
- **Desktop:** use the visible button when the browser supports the native prompt, or the install icon/menu item in the address bar/browser menu.

Installation requires HTTPS (GitHub Pages provides HTTPS) or localhost during development, a valid manifest and a registered service worker. The button does not claim that installation succeeded: it reports the native prompt result and listens for the browser's `appinstalled` event.

## Offline limitations

The **Install app** button remains visible in the top bar on mobile even while the navigation menu is collapsed.

The application shell and static assets are cached after the first visit. Language data packs may need to be downloaded once while online. Browser speech synthesis depends on voices installed on the device and may not be available offline for every language.

## QA

The Playwright suite checks both the native-prompt path (with a simulated browser event) and the manual-instructions fallback. The service-worker unit tests verify that the pair-aware lesson adapter is part of the cached shell.
