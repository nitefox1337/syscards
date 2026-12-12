SysCards Manager — Black Chrome icon update

This package uses the approved frameless chrome SC artwork as the single source for:
- icons/apple-touch-icon.png (180x180)
- icons/icon-192.png (192x192)
- icons/icon-512.png (512x512)

The same icon-512.png is used by the in-app startup splash screen.

Upload the contents of this folder to the app's existing deployment directory,
preserving the icons/ subfolder. Keep your existing service-worker.js if your
host already uses one; it was not part of the supplied project files.

iOS controls its native Home Screen launch presentation; the HTML splash is
shown once the app document begins rendering.
