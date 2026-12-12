SysCards Manager — Shared Logo Fix

This package updates the same approved chrome SC master artwork in every visible brand location.

Files to upload to the GitHub Pages site root:
- index.html
- manifest.webmanifest
- icons/apple-touch-icon.png
- icons/icon-192.png
- icons/icon-512.png

The HTML now uses the same cache-busted approved image for the startup splash and the in-page brand mark. The manifest icon URLs are also versioned. The service-worker registration requests an update check with HTTP cache bypass.

Important: the live site previously returned the old text-only “SC” header mark in its HTML. Uploading only the PNG files will not fix that. Replace index.html as well as the manifest and icons.

If an installed PWA still shows a stale page after deployment, fully close it and clear the site's stored data/cache, or uninstall and reinstall the PWA. An existing service worker may continue serving its old cached HTML until its own cache policy updates. The original service-worker.js was not included in the supplied project files, so this package does not replace it.

The app's card-management JavaScript and data model are otherwise unchanged.
