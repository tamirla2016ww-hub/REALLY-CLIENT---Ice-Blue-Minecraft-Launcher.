# Frozen Launcher

Frozen is an Android-focused Minecraft Java launcher project with an Ice Blue interface.

## Current project status

- Android launcher build is automated with GitHub Actions.
- The launcher branding is changed to Frozen with an Ice Blue accent.
- The More screen contains a Frozen Visuals preferences panel.
- A separate Fabric client mod project targets Minecraft Java 1.21.11.
- The first mod features being developed are an Ice Crosshair and a Keystrokes/FPS HUD.
- Frozen does not require a Millida account; it opens directly to Minecraft account selection.

## Minecraft account options

Frozen offers these Minecraft game-account methods without a Millida launcher login:

- **Microsoft** — sign in with a Microsoft account that owns Minecraft Java.
- **Offline nickname** — enter a Minecraft nickname (3–16 Latin letters, digits, or underscores) and launch an offline session.

Offline nickname mode does not verify ownership of Minecraft and does not grant access to servers that require an authenticated Microsoft account. Online-server access depends on each server's authentication settings. The Android build workflow assembles the debug variant, where both options are enabled.

The Frozen build removes the mandatory Millida sign-in gate and routes the Play button to Minecraft account selection. Microsoft OAuth and offline nickname login remain separate Minecraft account methods.

On first launch, choose Microsoft or create an offline nickname. No Millida account or Millida Launcher confirmation is needed.

## Important

The visual switches in the launcher are currently saved preferences only. They are not yet synchronized with the in-game mod. The Fabric mod and Android APK must pass their build workflows before release artifacts are provided. The mod has not yet been verified in a live Minecraft session.

## Build artifacts

Open the [Actions](../../actions) tab and select a successful run:
- **Frozen Android APK** produces `frozen-debug-apk`.
- **Frozen Visuals Fabric Mod** produces `frozen-visuals-fabric-1.21.11`.

## Upstream and licensing

The Android launcher currently uses the Millida launcher-mobile project as its engine. Frozen is an independent customization and is not the original Millida application. Upstream license and attribution notices must be preserved when redistributing builds.

The in-game visual module is a separate Fabric mod project.
