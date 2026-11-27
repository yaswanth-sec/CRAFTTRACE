# Mobile packaging

CraftTrace is a responsive PWA first, so it runs on Android, iPhone/iPad, Windows, macOS and other modern browsers. The PWA manifest and service worker allow supported browsers to install it to a home screen/desktop.

For native store builds, this folder contains Capacitor configuration. Build the web app/deploy it, copy the built web output into `www/`, then run `npm install`, `npx cap add android` for Android, or `npx cap add ios` on macOS with Xcode. Native signing and store submission are intentionally left to the developer because they require local Android Studio/Xcode accounts and certificates.
