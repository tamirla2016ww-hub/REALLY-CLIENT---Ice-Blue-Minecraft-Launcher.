# REALLY CLIENT — Android

Ice Blue Android launcher project, separate from the existing desktop Prism Launcher source.

This is the initial Android shell. It does not yet contain Millida's launcher engine, Minecraft runtime, or mod-loader installation logic.

## Build
Open the `android` folder in Android Studio, or run:

```bash
gradle :app:assembleDebug
```

The debug APK is generated at `app/build/outputs/apk/debug/app-debug.apk`.

## Planned work
- Integrate the Millida Android launcher engine under its GPL-3.0 license.
- Apply the Ice Blue REALLY CLIENT theme and branding.
- Add loader/version selection and mod/resource-pack management.
- Add an editor for touch controls.

The original desktop launcher files remain outside this Android project.
