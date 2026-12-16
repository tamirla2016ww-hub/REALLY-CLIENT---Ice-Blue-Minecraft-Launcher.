# Frozen Launcher

Frozen is an Android-focused Minecraft Java launcher project with an Ice Blue interface.

## Current project status

- Android launcher build is automated with GitHub Actions.
- The launcher branding is changed to Frozen with an Ice Blue accent.
- The More screen contains a Frozen Visuals preferences panel.
- A separate Fabric client mod project targets Minecraft Java 1.21.11.
- The first mod features being developed are an Ice Crosshair and a Keystrokes/FPS HUD.

## Important

The visual switches in the launcher are currently saved preferences only. They are not yet synchronized with the in-game mod. The Fabric mod and Android APK must pass their build workflows before release artifacts are provided. The mod has not yet been verified in a live Minecraft session.

## Build artifacts

Open the [Actions](../../actions) tab and select a successful run:
- **Frozen Android APK** produces `frozen-debug-apk`.
- **Frozen Visuals Fabric Mod** produces `frozen-visuals-fabric-1.21.11`.

## Upstream and licensing

The Android launcher currently uses the Millida launcher-mobile project as its engine. Frozen is an independent customization and is not the original Millida application. Upstream license and attribution notices must be preserved when redistributing builds.

The in-game visual module is a separate Fabric mod project.
