# REALLY CLIENT — Android

Ice Blue edition for Android phones and tablets. The Android app is built from the Millida Launcher Android engine; the desktop Prism Launcher source in the repository root is kept separate and unchanged.

## What is already provided by the Android engine

- Minecraft Java launcher and runtime management.
- Existing version and mod-loader installation support supplied by Millida.
- Mod/resource-pack management supplied by the upstream launcher.
- On-screen HUD editor: add and remove buttons, drag them to reposition, resize them, adjust opacity, configure key or mouse actions, and save layouts/profiles.
- Touch input and sensitivity settings.

The REALLY CLIENT build script applies the app name, separate application ID, and blue default accent during the build. These branding changes do not replace Millida's underlying launcher code.

## Build an APK

The GitHub Actions workflow checks out the pinned Millida source, applies branding, and runs:

```bash
./gradlew :app:assembleDebug
```

The APK is uploaded as the workflow artifact named `really-client-debug-apk`.

To start a build manually, open the repository's **Actions** tab, choose **REALLY CLIENT Android APK**, tap **Run workflow**, select branch `really-client-android`, and confirm.

## Important

This is an early branded build of the upstream launcher, not a completed independent launcher rewrite. Features and compatibility are inherited from the pinned Millida source. The first successful CI build still needs to be verified on a real Android device.

## Third-party source and license

Android engine: [millida/launcher-mobile](https://github.com/millida/launcher-mobile), pinned in the workflow to commit `3cf228ed8434c84b685d6cb8714be2fc39063758`.

Millida Launcher is distributed under GNU GPL version 3. Its license text is included as [LICENSE-MILLIDA](LICENSE-MILLIDA). Millida is a separate project; REALLY CLIENT is an independent community fork and is not an official Millida release.
