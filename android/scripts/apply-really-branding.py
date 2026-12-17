from pathlib import Path

project = Path(__file__).resolve().parents[2] / "millida-source"
if not (project / "settings.gradle.kts").is_file():
    raise SystemExit("Millida source checkout is missing; expected millida-source/settings.gradle.kts")

strings = project / "app/src/main/res/values/strings.xml"
strings.write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
    '    <string name="app_name">Frozen</string>\n'
    '</resources>\n',
    encoding="utf-8",
)

theme = project / "app/src/main/kotlin/net/millida/launcher/ui/Theme.kt"
source = theme.read_text(encoding="utf-8")
old = 'accentId: String = "green"'
if old not in source:
    raise SystemExit("Could not find the default accent setting in Millida Theme.kt")
source = source.replace(old, 'accentId: String = "blue"', 1)
# Frozen dark palette: deep navy surfaces with ice-blue accent instead of Millida green.
for before, after in {
    "Color(0xFF161718)": "Color(0xFF06152F)",
    "Color(0xFF1E1F20)": "Color(0xFF0A2144)",
    "Color(0xFF26272A)": "Color(0xFF0D2B57)",
    "Color(0xFF2A2B2E)": "Color(0xFF123568)",
    "Color(0xFF131314)": "Color(0xFF041026)",
    "Color(0xFFEDEFEE)": "Color(0xFFEAFBFF)",
    "Color(0xFF5EC64D)": "Color(0xFF28CFFF)",
    "Color(0x215EC64D)": "Color(0x2428CFFF)",
    "Color(0xFF334D32)": "Color(0xFF123B66)",
    "Color(0xFF11240E)": "Color(0xFF061D3C)",
}.items():
    source = source.replace(before, after)
theme.write_text(source, encoding="utf-8")

gradle = project / "app/build.gradle.kts"
source = gradle.read_text(encoding="utf-8")
# The mod-transfer screen uses Storage Access Framework's DocumentFile API.
# The upstream engine does not include this optional AndroidX library by default.
needle = 'dependencies {\n'
if needle not in source:
    raise SystemExit("Could not locate app dependencies block")
if 'androidx.documentfile:documentfile' not in source:
    source = source.replace(needle, needle + '    implementation("androidx.documentfile:documentfile:1.0.1")\n', 1)

old = 'applicationId = "net.millida.launcher"'
if old not in source:
    raise SystemExit("Could not find the Android applicationId in app/build.gradle.kts")
gradle.write_text(source.replace(old, 'applicationId = "com.reallyclient.launcher"', 1), encoding="utf-8")

# Keep both Minecraft account routes available in the Android debug build.
# The upstream launcher already implements Microsoft and offline-nickname auth;
# fail the build if a future upstream update silently removes either route.
for required in (
    'buildConfigField("boolean", "OFFLINE_LOGIN", "true")',
    'buildConfigField("boolean", "GUEST_LOGIN", "true")',
):
    if required not in source:
        raise SystemExit(f"Required login option is not enabled: {required}")

account_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/AccountScreen.kt"
account_source = account_screen.read_text(encoding="utf-8")
for required in (
    "BuildConfig.OFFLINE_LOGIN && BuildConfig.GUEST_LOGIN",
    "GameAccountWay.OFFLINE",
    "GameAccountWay.LICENCE",
):
    if required not in account_source:
        raise SystemExit(f"Expected Microsoft/offline account choice is missing: {required}")
print("Verified Microsoft licence login and offline nickname login are available in the Android debug build.")

# Frozen must never require a Millida launcher account before Minecraft can start.
# A new install goes straight to the game-account choice (Microsoft or offline nick).
gate = project / "core/src/main/kotlin/net/millida/launcher/core/account/LoginGate.kt"
gate_source = gate.read_text(encoding="utf-8")
gate_replacements = {
    "active == null -> Start.SIGN_IN": "active == null -> if (hasGame) Start.LOBBY else Start.GAME_STEP",
    "active == AccountKind.MILLIDA && !signedIn -> Start.SESSION_LOST": "active == AccountKind.MILLIDA && !signedIn -> if (hasGame) Start.LOBBY else Start.GAME_STEP",
    "fun guestAllowed(millidaEver: Boolean): Boolean = millidaEver": "fun guestAllowed(millidaEver: Boolean): Boolean = true",
    "fun afterRemoval(remaining: List<Account>): Boolean = remaining.isEmpty()": "fun afterRemoval(remaining: List<Account>): Boolean = false",
}
for old_text, new_text in gate_replacements.items():
    if old_text not in gate_source:
        raise SystemExit(f"Could not find Millida login gate rule: {old_text}")
    gate_source = gate_source.replace(old_text, new_text, 1)
gate.write_text(gate_source, encoding="utf-8")

# If an old Millida row is selected but its session is unavailable, select an existing
# Microsoft/offline game account instead, so Play never routes to Millida OAuth.
view_model = project / "app/src/main/kotlin/net/millida/launcher/LauncherViewModel.kt"
view_source = view_model.read_text(encoding="utf-8")
old_active = '''                val active = accounts.firstOrNull { it.id == stored.active }
                    ?: accounts.firstOrNull()
'''
new_active = '''                val preferred = accounts.firstOrNull { it.id == stored.active }
                val active = preferred?.takeUnless { it.kind == AccountKind.MILLIDA && !signedIn }
                    ?: accounts.firstOrNull { FirstRunGameStep.isGameAccount(it.kind) }
                    ?: accounts.firstOrNull()
                if (active != null && active.id != stored.active) prefs.activeAccountId = active.id
'''
if old_active not in view_source:
    raise SystemExit("Could not find active-account selection block")
view_source = view_source.replace(old_active, new_active, 1)
view_model.write_text(view_source, encoding="utf-8")

# Remove the Millida sign-in card from the Account screen; Minecraft account choices remain.
account_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/AccountScreen.kt"
account_source = account_screen.read_text(encoding="utf-8")
millida_entry = '''            if (!state.millidaSignedIn) {
                item(key = "millida-entry") {
                    MillidaEntryCard(onSignIn = model::loginMillida, modifier = Modifier.animateItem())
                }
            }
'''
if millida_entry not in account_source:
    raise SystemExit("Could not find Millida sign-in card in AccountScreen")
account_source = account_source.replace(millida_entry, "", 1)
account_source = account_source.replace(
    'val expired = state.sessionExpired?.takeIf { it == account?.kind }',
    'val expired = state.sessionExpired?.takeIf { it == account?.kind && it != AccountKind.MILLIDA }',
    1,
)
account_screen.write_text(account_source, encoding="utf-8")
print("Removed the mandatory Millida sign-in gate; Frozen opens the Minecraft account step and keeps Microsoft/offline game login.")

# Any legacy login-gate route must lead to the Minecraft account picker, never Millida OAuth.
main_activity = project / "app/src/main/kotlin/net/millida/launcher/MainActivity.kt"
main_source = main_activity.read_text(encoding="utf-8")
old_login_screen = "LoginScreen(state, model, onLeave = { moveTaskToBack(true) })"
if old_login_screen not in main_source:
    raise SystemExit("Could not find the legacy login screen route in MainActivity")
main_source = main_source.replace(old_login_screen, "GameAccountStep(state, model, onLeave = { moveTaskToBack(true) })", 1)
main_activity.write_text(main_source, encoding="utf-8")

# If Play is tapped without a saved game account, ask for a Minecraft account,
# not for a Millida launcher account.
launch_model = project / "app/src/main/kotlin/net/millida/launcher/LauncherViewModel.kt"
launch_source = launch_model.read_text(encoding="utf-8")
old_missing_account = '''        if (session == null) {
            state.update { it.copy(loginGate = true) }
            return
        }
'''
new_missing_account = '''        if (session == null) {
            state.update { it.copy(loginGate = false, gameStep = true) }
            return
        }
'''
if old_missing_account not in launch_source:
    raise SystemExit("Could not find the missing-game-account launch guard")
launch_source = launch_source.replace(old_missing_account, new_missing_account, 1)
launch_model.write_text(launch_source, encoding="utf-8")
print("Routed all legacy login gates to the Minecraft account picker; Play no longer opens Millida sign-in.")

# Mark the first-run game-account picker as pending so saving an offline nick
# closes the picker and returns the player to the Frozen lobby.
old_game_step = '''                    LoginGate.Start.GAME_STEP -> state.update { it.copy(gameStep = true) }
'''
new_game_step = '''                    LoginGate.Start.GAME_STEP -> {
                        prefs.firstRun = FirstRunGameStep.PENDING
                        state.update { it.copy(gameStep = true) }
                    }
'''
if old_game_step not in launch_source:
    raise SystemExit("Could not find initial game-account step routing")
launch_source = launch_source.replace(old_game_step, new_game_step, 1)
launch_model.write_text(launch_source, encoding="utf-8")
print("Marked Frozen's first-run Minecraft account selection as pending so it closes after adding a game account.")


# Keep the gate contract tests aligned with Frozen's no-Millida startup.
gate_test = project / "core/src/test/kotlin/net/millida/launcher/core/LoginGateTest.kt"
if gate_test.is_file():
    test_source = gate_test.read_text(encoding="utf-8")
    test_source = test_source.replace(
        'Case("новый игрок", null, false, "", false, LoginGate.Start.SIGN_IN, "без входа в Millida лобби не открывается")',
        'Case("новый игрок", null, false, "", false, LoginGate.Start.GAME_STEP, "сразу выбирает игровой аккаунт без входа в Millida")',
    )
    test_source = test_source.replace(
        'Case("все аккаунты удалены", null, false, FirstRunGameStep.DONE, false, LoginGate.Start.SIGN_IN, "играть не под кем, значит снова вход")',
        'Case("все аккаунты удалены", null, false, FirstRunGameStep.DONE, false, LoginGate.Start.GAME_STEP, "можно добавить игровой аккаунт без входа в Millida")',
    )
    test_source = test_source.replace(
        'Case("сессия Millida слетела", AccountKind.MILLIDA, false, FirstRunGameStep.DONE, false, LoginGate.Start.SESSION_LOST, "полузалогиненная оболочка без токена: друзья, кошелёк и хостинг молча мертвы")',
        'Case("сессия Millida слетела", AccountKind.MILLIDA, false, FirstRunGameStep.DONE, false, LoginGate.Start.GAME_STEP, "Millida больше не блокирует выбор игрового аккаунта")',
    )
    test_source = test_source.replace(
        'assertEquals("новичок обязан войти в Millida: гость — не обход аккаунта", false, LoginGate.guestAllowed(millidaEver = false))',
        'assertEquals("гостевой офлайн-вход доступен без аккаунта Millida", true, LoginGate.guestAllowed(millidaEver = false))',
    )
    test_source = test_source.replace(
        'assertEquals("без аккаунтов играть не под кем — нужен вход", true, LoginGate.afterRemoval(emptyList()))',
        'assertEquals("после удаления аккаунта Millida-вход не требуется", false, LoginGate.afterRemoval(emptyList()))',
    )
    gate_test.write_text(test_source, encoding="utf-8")



colors = project / "app/src/main/res/values/colors.xml"
color_source = colors.read_text(encoding="utf-8")
import re
color_source, count = re.subn(
    r'(<color name="ic_launcher_background">)[^<]*(</color>)',
    r'\g<1>#071B3B\g<2>',
    color_source,
    count=1,
)
if count != 1:
    raise SystemExit("Could not find the launcher icon background color")
colors.write_text(color_source, encoding="utf-8")

# Use Frozen's snowflake-F mark for both the app icon and in-launcher brand.
frozen_emblem = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#00000000" android:strokeColor="#78EFFF"
        android:strokeWidth="3.2" android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M54,8 L54,100 M8,54 L100,54 M21.5,21.5 L86.5,86.5 M86.5,21.5 L21.5,86.5
        M54,8 L45,20 M54,8 L63,20 M54,100 L45,88 M54,100 L63,88
        M8,54 L20,45 M8,54 L20,63 M100,54 L88,45 M100,54 L88,63
        M21.5,21.5 L22,37 M21.5,21.5 L37,22 M86.5,86.5 L86,71 M86.5,86.5 L71,86
        M86.5,21.5 L71,22 M86.5,21.5 L86,37 M21.5,86.5 L37,86 M21.5,86.5 L22,71"/>
    <path android:fillColor="#00000000" android:strokeColor="#D9FCFF"
        android:strokeWidth="4.2" android:strokeLineCap="square" android:strokeLineJoin="round"
        android:pathData="M42,34 H70 V43 H51 V50 H66 V59 H51 V76 H42 Z"/>
</vector>
'''
glyph = project / "app/src/main/res/drawable/ic_launcher_glyph.xml"
glyph.write_text(frozen_emblem, encoding="utf-8")
(project / "app/src/main/res/drawable/ic_brand_logo.xml").write_text(frozen_emblem, encoding="utf-8")
# Replace the upstream wordmark in the actual launcher UI, not only the Android app label.
brand_mark = project / "app/src/main/kotlin/net/millida/launcher/ui/BrandMark.kt"
brand_source = brand_mark.read_text(encoding="utf-8")
brand_source = brand_source.replace('contentDescription = "Millida"', 'contentDescription = "Frozen"')
brand_source = brand_source.replace('append("MILLIDA")', 'append("Frozen")')
brand_mark.write_text(brand_source, encoding="utf-8")

# Localized UI resources can contain the product name too. Update only translation
# assets; keep package names, deep links, upstream attribution and license notices intact.
translations = project / "app/src/main/assets/i18n"
if translations.is_dir():
    for translation in translations.glob("*.json"):
        text = translation.read_text(encoding="utf-8")
        updated = re.sub(r"(?i)\bMillida\b", "Frozen", text)
        if updated != text:
            translation.write_text(updated, encoding="utf-8")

print("Applied Frozen branding to the app label, in-app wordmark, translations, application ID, Ice Blue accent, and launcher icon.")

# Give the two game-account choices Frozen wording while preserving the
# upstream Microsoft OAuth and offline-authentication implementations.
account_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/AccountScreen.kt"
account_source = account_screen.read_text(encoding="utf-8")
account_replacements = {
    'tr("Лицензия")': 'tr("Microsoft")',
    'tr("Офлайн")': 'tr("Войти по нику")',
    'tr("нет Realms и нет лицензионных серверов")': 'tr("Офлайн-режим: без Realms и проверки лицензии")',
}
for old_text, new_text in account_replacements.items():
    if old_text not in account_source:
        raise SystemExit(f"Could not find account choice label: {old_text}")
    account_source = account_source.replace(old_text, new_text, 1)
account_screen.write_text(account_source, encoding="utf-8")
print("Applied Frozen labels to the Microsoft and offline nickname account choices.")

# Skip the upstream first-run slideshow and startup guide entirely. Frozen will
# provide its own optional help/tutorial later; the player should land directly
# on the Frozen dashboard without Millida onboarding or welcome overlays.
launcher_model = project / "app/src/main/kotlin/net/millida/launcher/LauncherViewModel.kt"
launcher_model_source = launcher_model.read_text(encoding="utf-8")
old_onboarding = "onboarding = !prefs.onboardingDone,"
if old_onboarding not in launcher_model_source:
    raise SystemExit("Could not find first-run onboarding state")
launcher_model_source = launcher_model_source.replace(old_onboarding, "onboarding = false,", 1)
launcher_model.write_text(launcher_model_source, encoding="utf-8")

main_activity = project / "app/src/main/kotlin/net/millida/launcher/MainActivity.kt"
main_activity_source = main_activity.read_text(encoding="utf-8")
main_activity_source = main_activity_source.replace("AmbientLayer(state, model)", "", 1)
onboarding_block = """                                if (state.onboarding) {
                                    val supportState by model.support.state.collectAsState()
                                    Onboarding(
                                        state.bundledRuntime,
                                        onDone = model::finishOnboarding,
                                        onTour = {
                                            model.finishOnboarding()
                                            model.ambient.startTour()
                                        },
                                        stats = supportState.anonymousStats,
                                        onStats = model.support::setAnonymousStats,
                                        onAnswers = model::sendSurvey,
                                    )
                                    if (modals.layers.isEmpty()) ToastHost(state, model, barShown = false, atTop = false)
                                }
"""
if onboarding_block not in main_activity_source:
    raise SystemExit("Could not find first-run onboarding UI block")
main_activity_source = main_activity_source.replace(onboarding_block, "", 1)
main_activity_source = main_activity_source.replace("if (!state.onboarding && state.releaseNotes == null) ShopWelcome(model)", "", 1)
millida_offer_block = """                                if (state.millidaModOffer != null) {
                                    MillidaModOfferDialog(
                                        onInstall = model::acceptMillidaModOffer,
                                        onDecline = model::declineMillidaModOffer,
                                        onCancel = model::cancelMillidaModOffer,
                                    )
                                }
"""
if millida_offer_block not in main_activity_source:
    raise SystemExit("Could not find Millida startup offer dialog")
main_activity_source = main_activity_source.replace(millida_offer_block, "", 1)
main_activity.write_text(main_activity_source, encoding="utf-8")
print("Removed Millida first-run slideshow, welcome splash, lobby tour, and shop welcome prompt; Frozen opens its own dashboard directly.")


# Add the first native FROZEN VISUALS panel to the launcher. These are saved
# preferences for the upcoming in-game client module; they are not advertised
# as active Minecraft effects until that module is integrated.
more_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/MoreScreen.kt"
more_source = more_screen.read_text(encoding="utf-8")
if "private fun FrozenVisualsSheet" not in more_source:
    import_marker = "import androidx.compose.material3.Text\n"
    if import_marker not in more_source:
        raise SystemExit("Could not locate MoreScreen Material3 imports")
    more_source = more_source.replace(
        import_marker,
        import_marker + "import androidx.compose.material3.Switch\n",
        1,
    )
    state_marker = "    var newsOpen by remember { mutableStateOf(false) }\n"
    if state_marker not in more_source:
        raise SystemExit("Could not locate MoreScreen state declarations")
    more_source = more_source.replace(
        state_marker,
        state_marker + "    var visualsOpen by remember { mutableStateOf(false) }\n"
        + "    if (visualsOpen) FrozenVisualsSheet(onDismiss = { visualsOpen = false })\n",
        1,
    )
    tile_marker = '''        item(key = "more-premium") {
            SlotTile(premiumEntry(), open, stepIn())
        }
'''
    if tile_marker not in more_source:
        raise SystemExit("Could not locate MoreScreen premium tile")
    more_source = more_source.replace(
        tile_marker,
        '''        item(key = "more-visuals") {
            MListRow(
                title = "FROZEN VISUALS",
                subtitle = tr("PvP HUD и настройки визуального мода"),
                icon = MIcons.settings,
                onClick = { visualsOpen = true },
                modifier = stepIn(),
            )
        }
''' + tile_marker,
        1,
    )
    sheet = r"""

@Composable
private fun FrozenVisualsSheet(onDismiss: () -> Unit) {
    val context = LocalContext.current
    val prefs = remember(context) {
        context.getSharedPreferences("frozen_visuals", android.content.Context.MODE_PRIVATE)
    }
    var crosshair by remember { mutableStateOf(prefs.getBoolean("crosshair", true)) }
    var hitParticles by remember { mutableStateOf(prefs.getBoolean("hit_particles", true)) }
    var jumpCircles by remember { mutableStateOf(prefs.getBoolean("jump_circles", false)) }
    var keystrokes by remember { mutableStateOf(prefs.getBoolean("keystrokes", true)) }
    var cps by remember { mutableStateOf(prefs.getBoolean("cps", true)) }
    var saturation by remember { mutableStateOf(prefs.getBoolean("saturation", true)) }
    var ping by remember { mutableStateOf(prefs.getBoolean("ping", true)) }
    var effects by remember { mutableStateOf(prefs.getBoolean("effects", true)) }
    var fullBright by remember { mutableStateOf(prefs.getBoolean("full_bright", false)) }

    MBottomSheet(onDismiss = onDismiss, title = "FROZEN VISUALS") {
        Text(
            tr("Настройки будущего клиентского визуального мода. Сейчас здесь сохраняются предпочтения; эффекты в Minecraft ещё не подключены."),
            style = MillidaType.small,
            color = millida.fgMuted,
        )
        Spacer(Modifier.height(12.dp))
        ReallyVisualToggle("Custom Crosshair", tr("Настройка прицела"), crosshair) {
            crosshair = it
            prefs.edit().putBoolean("crosshair", it).apply()
        }
        ReallyVisualToggle("Hit Particles", tr("Частицы попадания"), hitParticles) {
            hitParticles = it
            prefs.edit().putBoolean("hit_particles", it).apply()
        }
        ReallyVisualToggle("Jump Circles", tr("Круги при прыжке"), jumpCircles) {
            jumpCircles = it
            prefs.edit().putBoolean("jump_circles", it).apply()
        }
        ReallyVisualToggle("Keystrokes HUD", tr("Отображение нажатых клавиш"), keystrokes) {
            keystrokes = it
            prefs.edit().putBoolean("keystrokes", it).apply()
        }
        ReallyVisualToggle("CPS HUD", tr("Счётчик кликов в секунду"), cps) {
            cps = it
            prefs.edit().putBoolean("cps", it).apply()
        }
        ReallyVisualToggle("Saturation HUD", tr("Уровень насыщения"), saturation) {
            saturation = it
            prefs.edit().putBoolean("saturation", it).apply()
        }
        ReallyVisualToggle("Ping HUD", tr("Задержка соединения"), ping) {
            ping = it
            prefs.edit().putBoolean("ping", it).apply()
        }
        ReallyVisualToggle("Effects HUD", tr("Активные эффекты зелий"), effects) {
            effects = it
            prefs.edit().putBoolean("effects", it).apply()
        }
        ReallyVisualToggle("FullBright", tr("Повышенная яркость"), fullBright) {
            fullBright = it
            prefs.edit().putBoolean("full_bright", it).apply()
        }
    }
}

@Composable
private fun ReallyVisualToggle(
    title: String,
    subtitle: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit,
) {
    MListRow(
        title = title,
        subtitle = subtitle,
        plate = false,
        trailing = {
            Switch(checked = checked, onCheckedChange = onCheckedChange)
        },
    )
}
"""
    more_source += sheet
    more_screen.write_text(more_source, encoding="utf-8")

print("Added the FROZEN VISUALS preference panel to the More screen.")


# Wire the bundled Fabric client mod into each selected Fabric profile.
# The Android build workflow places both jars in app/src/main/assets.
installer = project / "app/src/main/kotlin/net/millida/launcher/FrozenVisualsInstaller.kt"
installer.write_text(r"""package net.millida.launcher

import android.content.Context
import java.io.File
import java.io.IOException
import java.util.Properties

/** Installs Frozen Visuals and exports launcher preferences to the Fabric profile. */
object FrozenVisualsInstaller {
    private const val PREFS = "frozen_visuals"
    private const val MOD = "frozen-visuals.jar"
    private const val API = "fabric-api.jar"

    @Throws(IOException::class)
    fun sync(context: Context, profileDir: File) {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val mods = File(profileDir, "mods")
        if (!prefs.getBoolean("enabled", true)) {
            listOf(MOD, API).forEach { name ->
                val active = File(mods, name)
                if (active.isFile) {
                    val disabled = File(mods, "$name.disabled")
                    if (disabled.exists() && !disabled.delete()) throw IOException("Cannot replace $disabled")
                    if (!active.renameTo(disabled)) throw IOException("Cannot disable $active")
                }
            }
            return
        }

        if (!mods.isDirectory && !mods.mkdirs()) throw IOException("Cannot create mods folder")
        installAsset(context, MOD, File(mods, MOD))
        installAsset(context, API, File(mods, API))
        listOf(MOD, API).forEach { name ->
            val disabled = File(mods, "$name.disabled")
            val active = File(mods, name)
            if (!active.exists() && disabled.isFile && !disabled.renameTo(active)) {
                throw IOException("Cannot enable $disabled")
            }
        }
        writeModConfig(profileDir, prefs)
    }

    private fun installAsset(context: Context, asset: String, target: File) {
        val temporary = File(target.parentFile, target.name + ".part")
        context.assets.open(asset).use { input ->
            temporary.outputStream().use { output -> input.copyTo(output) }
        }
        if (target.exists() && !target.delete()) {
            temporary.delete()
            throw IOException("Cannot replace $target")
        }
        if (!temporary.renameTo(target)) {
            temporary.delete()
            throw IOException("Cannot install $target")
        }
    }

    private fun writeModConfig(profileDir: File, prefs: android.content.SharedPreferences) {
        val configDir = File(profileDir, "config")
        if (!configDir.isDirectory && !configDir.mkdirs()) throw IOException("Cannot create config folder")
        val properties = Properties().apply {
            setProperty("hud", "true")
            setProperty("crosshair", prefs.getBoolean("crosshair", true).toString())
            setProperty("cps", prefs.getBoolean("cps", true).toString())
            setProperty("vitals", "true")
            setProperty("keystrokes", prefs.getBoolean("keystrokes", true).toString())
            setProperty("coordinates", prefs.getBoolean("coordinates", true).toString())
            setProperty("direction", prefs.getBoolean("direction", true).toString())
            setProperty("hunger", prefs.getBoolean("hunger", true).toString())
            setProperty("saturation", prefs.getBoolean("saturation", true).toString())
            setProperty("ping", prefs.getBoolean("ping", true).toString())
            setProperty("effects", prefs.getBoolean("effects", true).toString())
        }
        File(configDir, "frozen_visuals.properties").writer().use { properties.store(it, "Frozen Visuals settings") }
    }
}
""", encoding="utf-8")

launch_model = project / "app/src/main/kotlin/net/millida/launcher/GameLaunchModel.kt"
launch_source = launch_model.read_text(encoding="utf-8")
launch_marker = '''        val profile = container.profiles.load().firstOrNull { it.id == request.profileId }
            ?: throw IllegalStateException(tr("сборка не найдена"))
'''
if launch_marker not in launch_source:
    raise SystemExit("Could not locate selected profile in GameLaunchModel")
launch_source = launch_source.replace(
    launch_marker,
    launch_marker + '''
        if (profile.loader == LoaderKind.FABRIC) {
            withContext(Dispatchers.IO) {
                runCatching {
                    FrozenVisualsInstaller.sync(getApplication(), container.profiles.directory(profile))
                }.onFailure {
                    GameSession.note(sessionLog, "Frozen Visuals не установлен: ${it.message}")
                    throw IllegalStateException("Не удалось подключить Frozen Visuals: ${it.message ?: "ошибка"}")
                }
            }
        }
''',
    1,
)
launch_model.write_text(launch_source, encoding="utf-8")

more_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/MoreScreen.kt"
more_source = more_screen.read_text(encoding="utf-8")
enabled_marker = '    var crosshair by remember { mutableStateOf(prefs.getBoolean("crosshair", true)) }\n'
if enabled_marker not in more_source:
    raise SystemExit("Could not locate Frozen Visuals preferences")
more_source = more_source.replace(
    enabled_marker,
    '    var enabled by remember { mutableStateOf(prefs.getBoolean("enabled", true)) }\n' + enabled_marker,
    1,
)
sheet_marker = '        Spacer(Modifier.height(12.dp))\n        ReallyVisualToggle("Custom Crosshair"'
if sheet_marker not in more_source:
    raise SystemExit("Could not locate Frozen Visuals sheet controls")
more_source = more_source.replace(
    sheet_marker,
    '''        Spacer(Modifier.height(12.dp))
        ReallyVisualToggle("Frozen Visuals", tr("Автоматическая установка в сборку Fabric"), enabled) {
            enabled = it
            prefs.edit().putBoolean("enabled", it).apply()
        }
        ReallyVisualToggle("Custom Crosshair"''',
    1,
)
more_screen.write_text(more_source, encoding="utf-8")

print("Connected Frozen Visuals installation to selected Fabric profiles and added a master enable/disable switch.")


# Add the mod transfer utility directly to the real launcher's More screen.
# Uses Android's Storage Access Framework so Android 11+ users can select folders
# without requesting broad storage permissions.
more_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/MoreScreen.kt"
more_source = more_screen.read_text(encoding="utf-8")
imports = [
    "import android.net.Uri",
    "import androidx.activity.compose.rememberLauncherForActivityResult",
    "import androidx.activity.result.contract.ActivityResultContracts",
    "import androidx.documentfile.provider.DocumentFile",
    "import kotlinx.coroutines.launch",
    "import androidx.compose.runtime.rememberCoroutineScope",
]
for import_line in imports:
    if import_line not in more_source:
        marker = "package net.millida.launcher.ui\n"
        if marker not in more_source:
            raise SystemExit("Could not locate MoreScreen package declaration")
        more_source = more_source.replace(marker, marker + "\n" + import_line, 1)

state_marker = '    var newsOpen by remember { mutableStateOf(false) }\n'
if state_marker not in more_source:
    raise SystemExit("Could not locate MoreScreen news state for mod transfer integration")
if "var modTransferOpen by remember" not in more_source:
    more_source = more_source.replace(
        state_marker,
        state_marker
        + '    var modTransferOpen by remember { mutableStateOf(false) }\n'
        + '    if (modTransferOpen) FrozenModTransferSheet(onDismiss = { modTransferOpen = false })\n',
        1,
    )

tile_marker = '        item(key = "more-news") {'
if 'item(key = "more-mod-transfer")' not in more_source:
    if tile_marker not in more_source:
        raise SystemExit("Could not locate More screen news tile for mod transfer entry")
    more_source = more_source.replace(
        tile_marker,
        '''        item(key = "more-mod-transfer") {
            MListRow(
                title = tr("Перенос модов"),
                subtitle = tr("Скопировать .jar в другую сборку"),
                icon = MIcons.chest,
                onClick = { modTransferOpen = true },
                modifier = stepIn(),
            )
        }
''' + tile_marker,
        1,
    )

if "private fun FrozenModTransferSheet" not in more_source:
    more_source += r"""

@Composable
private fun FrozenModTransferSheet(onDismiss: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var sourceUri by remember { mutableStateOf<Uri?>(null) }
    var targetUri by remember { mutableStateOf<Uri?>(null) }
    var status by remember { mutableStateOf(tr("Выбери исходную и целевую папки mods.")) }
    var busy by remember { mutableStateOf(false) }

    val sourcePicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocumentTree()) { uri ->
        if (uri != null) {
            runCatching {
                context.contentResolver.takePersistableUriPermission(
                    uri,
                    android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION or
                        android.content.Intent.FLAG_GRANT_WRITE_URI_PERMISSION,
                )
            }
            sourceUri = uri
            status = tr("Исходная папка выбрана.")
        }
    }
    val targetPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocumentTree()) { uri ->
        if (uri != null) {
            runCatching {
                context.contentResolver.takePersistableUriPermission(
                    uri,
                    android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION or
                        android.content.Intent.FLAG_GRANT_WRITE_URI_PERMISSION,
                )
            }
            targetUri = uri
            status = tr("Папка назначения выбрана.")
        }
    }

    MBottomSheet(onDismiss = onDismiss, title = "FROZEN • MOD TRANSFER") {
        Text(
            tr("Выбери папку mods исходной сборки и папку mods другой сборки. Оригинальные файлы останутся на месте."),
            style = MillidaType.small,
            color = millida.fgMuted,
        )
        Spacer(Modifier.height(10.dp))
        MListRow(
            title = tr("1. Исходная папка mods"),
            subtitle = if (sourceUri == null) tr("Не выбрана") else tr("Папка выбрана ✓"),
            icon = MIcons.chest,
            onClick = { sourcePicker.launch(null) },
        )
        MListRow(
            title = tr("2. Папка назначения mods"),
            subtitle = if (targetUri == null) tr("Не выбрана") else tr("Папка выбрана ✓"),
            icon = MIcons.folder,
            onClick = { targetPicker.launch(null) },
        )
        Spacer(Modifier.height(8.dp))
        MTextButton(
            if (busy) tr("Копирование…") else tr("Скопировать все моды"),
            onClick = {
                val from = sourceUri
                val to = targetUri
                if (from == null || to == null || from == to) {
                    status = tr("Выбери две разные папки mods.")
                } else {
                    busy = true
                    scope.launch {
                        status = withContext(Dispatchers.IO) {
                            copyFrozenMods(context, from, to)
                        }
                        busy = false
                    }
                }
            },
        )
        Spacer(Modifier.height(8.dp))
        Text(status, style = MillidaType.small, color = millida.accentText)
        Text(
            tr("Копируются только .jar-файлы. Совпадающие имена пропускаются, перезаписи нет."),
            style = MillidaType.small,
            color = millida.fgFaint,
        )
    }
}

private fun copyFrozenMods(context: android.content.Context, sourceUri: Uri, targetUri: Uri): String {
    val source = DocumentFile.fromTreeUri(context, sourceUri)
        ?: return "Не удалось открыть исходную папку."
    val target = DocumentFile.fromTreeUri(context, targetUri)
        ?: return "Не удалось открыть папку назначения."
    if (!source.isDirectory || !target.isDirectory) return "Нужно выбрать две папки."
    if (sourceUri == targetUri) return "Выбери две разные папки."
    val mods = source.listFiles().filter {
        it.isFile && it.name?.endsWith(".jar", ignoreCase = true) == true
    }
    if (mods.isEmpty()) return "В исходной папке не найдено .jar-модов."

    var copied = 0
    var skipped = 0
    var failed = 0
    for (mod in mods) {
        val name = mod.name
        if (name == null) {
            failed++
            continue
        }
        if (target.findFile(name) != null) {
            skipped++
            continue
        }
        val destination = target.createFile("application/java-archive", name)
        if (destination == null) {
            failed++
            continue
        }
        try {
            val input = context.contentResolver.openInputStream(mod.uri)
                ?: throw IllegalStateException("Не удалось прочитать $name")
            val output = context.contentResolver.openOutputStream(destination.uri)
                ?: throw IllegalStateException("Не удалось записать $name")
            input.use { src -> output.use { dst -> src.copyTo(dst) } }
            copied++
        } catch (_: Exception) {
            destination.delete()
            failed++
        }
    }
    return "Готово: скопировано $copied, пропущено $skipped, ошибок $failed."
}
"""
more_screen.write_text(more_source, encoding="utf-8")
print("Integrated the .jar mod transfer sheet into the launcher's More screen.")


# Replace the upstream wide home lobby with the native Frozen desktop-style dashboard.
home_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/HomeScreen.kt"
home_source = home_screen.read_text(encoding="utf-8")
home_source = home_source.replace("import net.millida.launcher.ui.home.WideLobby\n", "import net.millida.launcher.ui.home.WideLobby\nimport net.millida.launcher.ui.home.FrozenWideLobby\n")
if "FrozenWideLobby(" not in home_source:
    if "        WideLobby(\n" not in home_source:
        raise SystemExit("Could not find the real wide lobby call in HomeScreen.kt")
    home_source = home_source.replace("        WideLobby(\n", "        FrozenWideLobby(\n", 1)
    home_screen.write_text(home_source, encoding="utf-8")

frozen_home = project / "app/src/main/kotlin/net/millida/launcher/ui/home/FrozenWideLobby.kt"
frozen_home.write_text(r"""package net.millida.launcher.ui.home

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import net.millida.launcher.UiState
import net.millida.launcher.core.premium.PremiumPack
import net.millida.launcher.core.profile.Profile
import net.millida.launcher.ui.character.CharacterLook

private val FrozenCyan = Color(0xFF65E7FF)
private val FrozenNight = Color(0xFF03132D)
private val FrozenText = Color(0xFFEAFBFF)
private val FrozenMuted = Color(0xFF9DC9EC)

@Composable
internal fun FrozenWideLobby(
    state: UiState,
    lobby: LobbyState,
    look: CharacterLook,
    active: Profile?,
    hostedCount: Int,
    shopAlert: Boolean,
    bonusReady: Boolean,
    recommend: PremiumPack?,
    banners: List<LobbyBanner>,
    bannerStart: Int,
    actions: WideLobbyActions,
    accountMenu: @Composable (maxHeight: Dp, close: () -> Unit, modifier: Modifier) -> Unit,
    modifier: Modifier = Modifier,
) {
    var accountOpen by remember { mutableStateOf(false) }
    BoxWithConstraints(modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF082F68), FrozenNight, Color(0xFF020918))))) {
        Row(Modifier.fillMaxSize().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Column(
                Modifier.width(174.dp).fillMaxHeight().background(Color(0xD9041B3C), RoundedCornerShape(20.dp))
                    .border(1.dp, Color(0xFF126CC0), RoundedCornerShape(20.dp)).padding(12.dp),
                verticalArrangement = Arrangement.spacedBy(7.dp)
            ) {
                Text("❄", color = FrozenCyan, fontSize = 54.sp, modifier = Modifier.align(Alignment.CenterHorizontally))
                Text("FROZEN", color = Color.White, fontSize = 23.sp, fontWeight = FontWeight.Black, modifier = Modifier.align(Alignment.CenterHorizontally))
                Text("MINECRAFT CLIENT", color = FrozenCyan, fontSize = 9.sp, letterSpacing = 1.5.sp, modifier = Modifier.align(Alignment.CenterHorizontally))
                Spacer(Modifier.height(14.dp))
                FrozenNav("⌂", "Главная", true) {}
                FrozenNav("⬡", "Сборки") { actions.onPick() }
                FrozenNav("✦", "Моды") { actions.onPick() }
                FrozenNav("▧", "Ресурспаки") { actions.onPick() }
                FrozenNav("❄", "Шейдеры") { actions.onPick() }
                FrozenNav("⚙", "Настройки") { actions.onSettings() }
                FrozenNav("♙", "Скин") { actions.onCharacter() }
                Spacer(Modifier.weight(1f))
                FrozenPanel(Modifier.fillMaxWidth()) {
                    Text("АККАУНТ", color = FrozenCyan, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                    Text("Профиль игрока", color = FrozenText, fontSize = 13.sp)
                    Button(onClick = { accountOpen = !accountOpen }, modifier = Modifier.fillMaxWidth(),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0B5798))) {
                        Text(if (accountOpen) "Закрыть" else "Аккаунт")
                    }
                }
            }
            Column(Modifier.weight(1f).fillMaxHeight(), verticalArrangement = Arrangement.spacedBy(11.dp)) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text("FROZEN LAUNCHER", color = FrozenText, fontSize = 20.sp, fontWeight = FontWeight.Black, letterSpacing = 1.sp)
                    Spacer(Modifier.weight(1f))
                    Text("❄  1.21.11  •  FABRIC", color = FrozenCyan, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    Spacer(Modifier.width(12.dp))
                    Button(onClick = actions.onSettings, colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0B3D72))) { Text("⚙") }
                }
                FrozenPanel(Modifier.fillMaxWidth().weight(0.90f)) {
                    Box(Modifier.fillMaxSize()) {
                        Column(Modifier.align(Alignment.CenterStart).fillMaxWidth(0.76f), verticalArrangement = Arrangement.spacedBy(7.dp)) {
                            Text("❄ FROZEN", color = Color.White, fontSize = 38.sp, fontWeight = FontWeight.Black, letterSpacing = 2.sp)
                            Text("ИГРАЙ. НАСТРАИВАЙ. ПОБЕЖДАЙ.", color = FrozenCyan, fontSize = 16.sp, fontWeight = FontWeight.ExtraBold)
                            Text("Ледяной интерфейс для Minecraft Java", color = FrozenText, fontSize = 13.sp)
                            Text("ВИЗУАЛЫ   •   FPS BOOSTER   •   УДОБНЫЙ ЛАУНЧЕР", color = FrozenMuted, fontSize = 10.sp)
                        }
                        Text("✧", color = FrozenCyan, fontSize = 82.sp, modifier = Modifier.align(Alignment.CenterEnd).padding(end = 18.dp))
                    }
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
                    FrozenPanel(Modifier.weight(1f)) {
                        Text("❄ Frozen 1.21.11", color = FrozenText, fontSize = 18.sp, fontWeight = FontWeight.Bold)
                        Text("Fabric  •  Визуалы  •  FPS Booster  •  PvP", color = FrozenCyan, fontSize = 11.sp)
                    }
                    Button(onClick = actions.onPlay, modifier = Modifier.height(66.dp).widthIn(min = 150.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF087FEA)),
                        shape = RoundedCornerShape(16.dp)) {
                        Text("▶  ИГРАТЬ", fontSize = 19.sp, fontWeight = FontWeight.Black)
                    }
                }
                Text("ВОЗМОЖНОСТИ", color = FrozenCyan, fontWeight = FontWeight.Bold, fontSize = 13.sp, letterSpacing = 2.sp)
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    FrozenFeature("ϟ", "FPS Booster", "Меньше лагов", Modifier.weight(1f)) { actions.onPick() }
                    FrozenFeature("✧", "PvP Visuals", "Эффекты и HUD", Modifier.weight(1f)) { actions.onPick() }
                    FrozenFeature("⚔", "Анимации", "Следы и эффекты", Modifier.weight(1f)) { actions.onPick() }
                    FrozenFeature("⬡", "Сборки", "Управление версиями", Modifier.weight(1f)) { actions.onPick() }
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    FrozenPanel(Modifier.weight(1f)) {
                        Text("ПОПУЛЯРНЫЕ СБОРКИ", color = FrozenText, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            listOf("Frozen PvP", "Frozen Visuals", "Frozen FPS").forEach { label ->
                                Surface(modifier = Modifier.weight(1f).clickable { actions.onPick() },
                                    color = Color(0xFF0B3970), shape = RoundedCornerShape(10.dp)) {
                                    Column(Modifier.padding(8.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                                        Text("❄", color = FrozenCyan, fontSize = 22.sp)
                                        Text(label, color = FrozenText, fontSize = 10.sp, textAlign = TextAlign.Center, fontWeight = FontWeight.Bold)
                                        Text("1.21.11", color = FrozenMuted, fontSize = 9.sp)
                                    }
                                }
                            }
                        }
                    }
                    FrozenPanel(Modifier.weight(1f)) {
                        Text("БЫСТРЫЙ ДОСТУП", color = FrozenText, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                        FrozenSmallAction("Друзья", actions.onFriends)
                        FrozenSmallAction("Магазин", actions.onShop)
                        FrozenSmallAction("Играть с друзьями", actions.onParty)
                    }
                }
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text("●  Готов к запуску", color = Color(0xFF61F0A4), fontSize = 11.sp)
                    Spacer(Modifier.weight(1f))
                    Text("FROZEN • ICE BLUE EDITION", color = FrozenCyan, fontSize = 10.sp)
                }
            }
        }
        if (accountOpen) accountMenu(maxHeight * 0.75f, { accountOpen = false }, Modifier.align(Alignment.TopEnd).padding(18.dp))
    }
}

@Composable
private fun FrozenNav(icon: String, label: String, selected: Boolean = false, onClick: () -> Unit) {
    Row(Modifier.fillMaxWidth().background(if (selected) Color(0xFF087FEA) else Color.Transparent, RoundedCornerShape(11.dp))
        .clickable(onClick = onClick).padding(horizontal = 10.dp, vertical = 11.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(icon, color = FrozenCyan, fontSize = 20.sp)
        Spacer(Modifier.width(10.dp))
        Text(label, color = FrozenText, fontSize = 12.sp, fontWeight = if (selected) FontWeight.Bold else FontWeight.Medium)
    }
}

@Composable
private fun FrozenPanel(modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Column(modifier.background(Brush.verticalGradient(listOf(Color(0xE9103E78), Color(0xE8091D3D))), RoundedCornerShape(16.dp))
        .border(1.dp, Color(0xFF167DCE), RoundedCornerShape(16.dp)).padding(13.dp),
        verticalArrangement = Arrangement.spacedBy(7.dp), content = content)
}

@Composable
private fun FrozenFeature(icon: String, title: String, detail: String, modifier: Modifier = Modifier, onClick: () -> Unit) {
    Column(modifier.background(Color(0xD9082A58), RoundedCornerShape(14.dp)).border(1.dp, Color(0xFF167DCE), RoundedCornerShape(14.dp))
        .clickable(onClick = onClick).padding(11.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
        Text(icon, color = FrozenCyan, fontSize = 25.sp)
        Text(title, color = FrozenText, fontWeight = FontWeight.Bold, fontSize = 11.sp)
        Text(detail, color = FrozenMuted, fontSize = 9.sp)
    }
}

@Composable
private fun FrozenSmallAction(label: String, onClick: () -> Unit) {
    Text(label, color = FrozenCyan, fontSize = 11.sp, modifier = Modifier.fillMaxWidth().clickable(onClick = onClick).padding(vertical = 4.dp))
}
""", encoding="utf-8")
print("Installed FrozenWideLobby source and redirected the real desktop lobby to it.")


# Replace the stock portrait home list with the Frozen mobile dashboard.
phone_block = '''    } else {
        MScreen(
            modifier = modifier.then(tourScroll.listView.modifier),
            listState = tourScroll.listState,
            spacing = 14.dp,
        ) {
            item(key = "top", contentType = "top") { topRow() }
            item(key = "stage", contentType = "stage") { stage() }
            item(key = "hero", contentType = "hero") { hero() }
            shelves()
            item(key = "tiles", contentType = "tiles") { tiles() }
            servers()
            sections()
        }
    }
'''
phone_replacement = '''    } else {
        FrozenPhoneHome(
            modifier = modifier,
            active = active,
            onPlay = {
                if (active == null) {
                    openCreate(null)
                } else {
                    model.selectBuild(active)
                    model.play(active)
                }
            },
            onBuilds = { model.open(Screen.BUILD) },
            onMods = { model.open(Screen.CATALOG); model.catalogModel.setTab(CatalogTab.MODS) },
            onPvpMods = { model.open(Screen.CATALOG); model.catalogModel.setTab(CatalogTab.MODS); model.catalogModel.setQuery("pvp") },
            onResources = { model.open(Screen.CATALOG); model.catalogModel.setTab(CatalogTab.RESOURCE_PACKS) },
            onShaders = { model.open(Screen.CATALOG); model.catalogModel.setTab(CatalogTab.SHADERS) },
            onVisuals = { model.open(Screen.MORE) },
            onSettings = { model.open(Screen.SETTINGS) },
            onCharacter = { model.open(Screen.SKINS) },
        )
    }
'''
if phone_block not in home_source:
    raise SystemExit("Could not locate the stock portrait home block")
home_source = home_source.replace(phone_block, phone_replacement, 1)
if "import net.millida.launcher.ui.home.FrozenPhoneHome" not in home_source:
    home_source = home_source.replace(
        "import net.millida.launcher.ui.home.WideLobby\n",
        "import net.millida.launcher.ui.home.WideLobby\nimport net.millida.launcher.ui.home.FrozenPhoneHome\n",
        1,
    )
home_screen.write_text(home_source, encoding="utf-8")

phone_home = project / "app/src/main/kotlin/net/millida/launcher/ui/home/FrozenPhoneHome.kt"
phone_home.write_text(r"""package net.millida.launcher.ui.home

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import net.millida.launcher.core.profile.Profile

private val PhoneIce = Color(0xFF62E8FF)
private val PhoneText = Color(0xFFEAFBFF)
private val PhoneMuted = Color(0xFF9CC9ED)

@Composable
internal fun FrozenPhoneHome(
    modifier: Modifier = Modifier,
    active: Profile?,
    onPlay: () -> Unit,
    onBuilds: () -> Unit,
    onMods: () -> Unit,
    onPvpMods: () -> Unit,
    onResources: () -> Unit,
    onShaders: () -> Unit,
    onVisuals: () -> Unit,
    onSettings: () -> Unit,
    onCharacter: () -> Unit,
) {
    LazyColumn(
        modifier = modifier.fillMaxSize().background(
            Brush.verticalGradient(listOf(Color(0xFF082F68), Color(0xFF03132D), Color(0xFF020918)))
        ),
        contentPadding = PaddingValues(horizontal = 16.dp, vertical = 12.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp),
    ) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("❄", color = PhoneIce, fontSize = 34.sp)
                Spacer(Modifier.width(9.dp))
                Column {
                    Text("FROZEN", color = PhoneText, fontSize = 25.sp, fontWeight = FontWeight.Black, letterSpacing = 2.sp)
                    Text("MINECRAFT JAVA • ICE BLUE", color = PhoneIce, fontSize = 9.sp, letterSpacing = 1.4.sp)
                }
                Spacer(Modifier.weight(1f))
                Text("⚙", color = PhoneIce, fontSize = 24.sp,
                    modifier = Modifier.clickable(onClick = onSettings).padding(8.dp))
            }
        }
        item {
            Column(
                Modifier.fillMaxWidth().background(
                    Brush.linearGradient(listOf(Color(0xFF0756A8), Color(0xFF061A43), Color(0xFF087BC6))),
                    RoundedCornerShape(22.dp)
                ).border(1.dp, Color(0xFF42D9FF), RoundedCornerShape(22.dp)).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text("❄ FROZEN CLIENT", color = Color.White, fontSize = 27.sp, fontWeight = FontWeight.Black)
                Text("ИГРАЙ. НАСТРАИВАЙ. ПОБЕЖДАЙ.", color = PhoneIce, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                Text("Твой Minecraft Java — в одном лаунчере.", color = PhoneText, fontSize = 12.sp)
            }
        }
        item {
            Column(
                Modifier.fillMaxWidth().background(Color(0xE90A2A55), RoundedCornerShape(18.dp))
                    .border(1.dp, Color(0xFF167DCE), RoundedCornerShape(18.dp)).padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text("ТЕКУЩАЯ СБОРКА", color = PhoneIce, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.4.sp)
                Text(active?.name ?: "Сборка не выбрана", color = PhoneText, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                Text("Minecraft Java • Fabric и Frozen Visuals", color = PhoneMuted, fontSize = 11.sp)
                Button(
                    onClick = onPlay,
                    modifier = Modifier.fillMaxWidth().height(54.dp),
                    shape = RoundedCornerShape(14.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF087FEA)),
                ) {
                    Text(if (active == null) "＋ СОЗДАТЬ СБОРКУ" else "▶  ИГРАТЬ", fontSize = 17.sp, fontWeight = FontWeight.Black)
                }
                Text("Запуск выполняется через игровой движок лаунчера.", color = PhoneMuted, fontSize = 10.sp)
            }
        }
        item {
            Text("БЫСТРЫЙ ДОСТУП", color = PhoneIce, fontSize = 12.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp)
            Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                PhoneTile("⬡", "Сборки", "Версии и Fabric", Modifier.weight(1f), onBuilds)
                PhoneTile("✦", "Моды", "Каталог модов", Modifier.weight(1f), onMods)
            }
            Spacer(Modifier.height(9.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                PhoneTile("⚔", "PvP-моды", "Поиск PvP-модов", Modifier.weight(1f), onPvpMods)
                PhoneTile("▧", "Ресурспаки", "Каталог .zip", Modifier.weight(1f), onResources)
            }
            Spacer(Modifier.height(9.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                PhoneTile("❄", "Шейдеры", "Каталог шейдеров", Modifier.weight(1f), onShaders)
                PhoneTile("✦", "Визуалы", "HUD и эффекты", Modifier.weight(1f), onVisuals)
            }
            Spacer(Modifier.height(9.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                PhoneTile("♙", "Скин", "Персонаж", Modifier.weight(1f), onCharacter)
                PhoneTile("⚙", "Настройки", "Параметры игры", Modifier.weight(1f), onSettings)
            }
        }
        item {
            Column(
                Modifier.fillMaxWidth().background(Color(0xD908244A), RoundedCornerShape(16.dp))
                    .border(1.dp, Color(0xFF126CC0), RoundedCornerShape(16.dp)).padding(14.dp),
                verticalArrangement = Arrangement.spacedBy(5.dp),
            ) {
                Text("FROZEN VISUALS", color = PhoneIce, fontWeight = FontWeight.Bold, fontSize = 14.sp)
                Text("PvP HUD • CPS • FPS Booster • снежные следы", color = PhoneText, fontSize = 11.sp)
                Text("Настройки визуального мода доступны в разделе «Ещё» → Frozen Visuals.", color = PhoneMuted, fontSize = 10.sp)
            }
        }
        item {
            Text("FROZEN • ICE BLUE EDITION", color = PhoneIce, fontSize = 10.sp,
                textAlign = TextAlign.Center, modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp))
        }
    }
}

@Composable
private fun PhoneTile(icon: String, title: String, detail: String, modifier: Modifier, onClick: () -> Unit) {
    Column(
        modifier.background(Color(0xD9082A58), RoundedCornerShape(14.dp))
            .border(1.dp, Color(0xFF167DCE), RoundedCornerShape(14.dp))
            .clickable(onClick = onClick).padding(13.dp),
        verticalArrangement = Arrangement.spacedBy(5.dp),
    ) {
        Text(icon, color = PhoneIce, fontSize = 23.sp)
        Text(title, color = PhoneText, fontSize = 13.sp, fontWeight = FontWeight.Bold)
        Text(detail, color = PhoneMuted, fontSize = 10.sp)
    }
}
""", encoding="utf-8")
print("Installed Frozen portrait dashboard and connected its Play button to the real selected-profile launch callback.")


# Wire the Frozen mobile dashboard to the real multi-account screen.
# AccountScreen already supports adding, switching, and removing stored game accounts;
# expose it directly instead of leaving a decorative profile label.
phone_home = project / "app/src/main/kotlin/net/millida/launcher/ui/home/FrozenPhoneHome.kt"
phone_source = phone_home.read_text(encoding="utf-8")
phone_source = phone_source.replace(
    "    onCharacter: () -> Unit,\n)",
    "    onCharacter: () -> Unit,\n    onAccounts: () -> Unit,\n)",
    1,
)
header_anchor = '''                Spacer(Modifier.weight(1f))
                Text("⚙", color = PhoneIce, fontSize = 24.sp,
                    modifier = Modifier.clickable(onClick = onSettings).padding(8.dp))
'''
header_replacement = '''                Spacer(Modifier.weight(1f))
                Text("♙", color = PhoneIce, fontSize = 24.sp,
                    modifier = Modifier.clickable(onClick = onAccounts).padding(8.dp))
                Text("⚙", color = PhoneIce, fontSize = 24.sp,
                    modifier = Modifier.clickable(onClick = onSettings).padding(8.dp))
'''
if header_anchor not in phone_source:
    raise SystemExit("Could not find Frozen phone header actions")
phone_source = phone_source.replace(header_anchor, header_replacement, 1)
phone_home.write_text(phone_source, encoding="utf-8")

home_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/HomeScreen.kt"
home_source = home_screen.read_text(encoding="utf-8")
phone_call = home_source.find("FrozenPhoneHome(")
anchor = '            onCharacter = { model.open(Screen.SKINS) },\n'
anchor_at = home_source.find(anchor, phone_call)
if phone_call < 0 or anchor_at < 0:
    raise SystemExit("Could not find the FrozenPhoneHome character action")
insert_at = anchor_at + len(anchor)
home_source = home_source[:insert_at] + '            onAccounts = { model.open(Screen.ACCOUNT) },\n' + home_source[insert_at:]
home_screen.write_text(home_source, encoding="utf-8")
print("Connected the Frozen phone account icon to the real account manager (add, switch, remove).")


# Remove promotional server banner images from the server directory.
# Keep the functional server list, player counts, MOTD, filters, and Join buttons.
servers_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/ServersScreen.kt"
servers_source = servers_screen.read_text(encoding="utf-8")
banner_block = '''        val banner = server.bannerUrl?.trim().orEmpty()
        var bannerFailed by remember(banner) { mutableStateOf(false) }
        if (banner.isNotEmpty() && !bannerFailed) {
            Spacer(Modifier.height(10.dp))
            AsyncImage(
                model = banner,
                contentDescription = null,
                modifier = Modifier
                    .fillMaxWidth()
                    .aspectRatio(BANNER_RATIO)
                    .clip(MillidaShape.control),
                contentScale = ContentScale.Crop,
                onError = { bannerFailed = true },
            )
        } else if (server.motd.isNotBlank()) {
            Spacer(Modifier.height(10.dp))
            MotdPlate(server.motd, maxLines = 2)
        } else if (about.isNotEmpty()) {
            Spacer(Modifier.height(8.dp))
            Text(
                about,
                style = MillidaType.small,
                color = colors.fgSubtle,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
        }
'''
banner_replacement = '''        if (server.motd.isNotBlank()) {
            Spacer(Modifier.height(10.dp))
            MotdPlate(server.motd, maxLines = 2)
        } else if (about.isNotEmpty()) {
            Spacer(Modifier.height(8.dp))
            Text(
                about,
                style = MillidaType.small,
                color = colors.fgSubtle,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
        }
'''
if banner_block not in servers_source:
    raise SystemExit("Could not find server banner block")
servers_source = servers_source.replace(banner_block, banner_replacement, 1)
wide_banner = '''        if (roomy) {
            Spacer(Modifier.width(14.dp))
            ServerBannerSlot(server)
        }
'''
if wide_banner not in servers_source:
    raise SystemExit("Could not find wide server banner slot")
servers_source = servers_source.replace(wide_banner, "", 1)
servers_screen.write_text(servers_source, encoding="utf-8")
print("Removed server advertising banner images while keeping server search and direct joining.")


# Preserve the latest crash report locally after a successful automatic upload.
# The active last.txt can still be cleared to avoid duplicate uploads, while
# last-sent.txt remains available for the Frozen diagnostics screen.
crash_guard = project / "app/src/main/kotlin/net/millida/launcher/CrashGuard.kt"
crash_source = crash_guard.read_text(encoding="utf-8")
old_send = """            client.error(ErrorReport.fromCrash(record, release, masks))
            clearIfSame(context, text)
"""
new_send = """            client.error(ErrorReport.fromCrash(record, release, masks))
            archive(context, text)
            clearIfSame(context, text)
"""
if old_send not in crash_source:
    raise SystemExit("Could not locate CrashGuard successful-send block")
crash_source = crash_source.replace(old_send, new_send, 1)
anchor = """    fun clear(context: Context) {
        file(context).delete()
    }

"""
addition = """    /** Latest report retained for local diagnostics after automatic upload. */
    fun archivedReport(context: Context): String? {
        val archived = File(File(context.filesDir, FOLDER), "last-sent.txt")
        return runCatching { archived.readText() }.getOrNull()?.takeIf { it.isNotBlank() }
    }

    private fun archive(context: Context, text: String) {
        val archived = File(File(context.filesDir, FOLDER), "last-sent.txt")
        archived.parentFile?.mkdirs()
        archived.writeText(text)
    }

"""
if anchor not in crash_source:
    raise SystemExit("Could not locate CrashGuard clear() insertion point")
crash_source = crash_source.replace(anchor, anchor + addition, 1)
crash_guard.write_text(crash_source, encoding="utf-8")
print("Patched CrashGuard to retain a local copy of the most recently uploaded crash report.")
 
# Add a user-visible diagnostics sheet for the retained crash report.
more_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/MoreScreen.kt"
more_source = more_screen.read_text(encoding="utf-8")
if "private fun FrozenCrashDiagnosticsSheet" not in more_source:
    more_source = more_source.replace(
        "import androidx.compose.ui.text.font.FontWeight\n",
        "import androidx.compose.ui.text.font.FontWeight\n"
        + "import androidx.compose.ui.text.AnnotatedString\n"
        + "import androidx.compose.ui.platform.LocalClipboardManager\n",
        1,
    )
    more_source = more_source.replace(
        "import net.millida.launcher.Area\n",
        "import net.millida.launcher.Area\n"
        + "import net.millida.launcher.CrashGuard\n",
        1,
    )
    more_source = more_source.replace(
        "    var newsOpen by remember { mutableStateOf(false) }\n"
        + "    if (newsOpen) McNewsSheet(model, onDismiss = { newsOpen = false })\n",
        "    var newsOpen by remember { mutableStateOf(false) }\n"
        + "    var diagnosticsOpen by remember { mutableStateOf(false) }\n"
        + "    if (newsOpen) McNewsSheet(model, onDismiss = { newsOpen = false })\n"
        + "    if (diagnosticsOpen) FrozenCrashDiagnosticsSheet(onDismiss = { diagnosticsOpen = false })\n",
        1,
    )
    news_row = '''        item(key = "more-news") {
            MListRow(title = tr("Новости Minecraft"), icon = MIcons.book, onClick = { newsOpen = true }, modifier = stepIn())
        }
'''
    if news_row not in more_source:
        raise SystemExit("Could not locate Minecraft news row for diagnostics entry")
    more_source = more_source.replace(
        news_row,
        news_row + '''        item(key = "more-diagnostics") {
            MListRow(
                title = tr("Диагностика Frozen"),
                subtitle = tr("Последний отчёт о вылете"),
                icon = MIcons.settings,
                onClick = { diagnosticsOpen = true },
                modifier = stepIn(),
            )
        }
''',
        1,
    )
    more_source += '''

@Composable
private fun FrozenCrashDiagnosticsSheet(onDismiss: () -> Unit) {
    val context = LocalContext.current
    val clipboard = LocalClipboardManager.current
    var refresh by remember { mutableStateOf(0) }
    val report = remember(refresh) {
        CrashGuard.report(context) ?: CrashGuard.archivedReport(context)
    }
    MBottomSheet(onDismiss = onDismiss, title = tr("Диагностика Frozen")) {
        Text(
            tr("Здесь хранится последний локальный отчёт об ошибке Minecraft или лаунчера."),
            style = MillidaType.small,
            color = millida.fgMuted,
        )
        Spacer(Modifier.height(10.dp))
        if (report.isNullOrBlank()) {
            Text(
                tr("Сохранённых отчётов пока нет."),
                style = MillidaType.body,
                color = millida.fgSubtle,
            )
        } else {
            Text(
                report.take(12000),
                style = MillidaType.small,
                color = millida.fg,
            )
            Spacer(Modifier.height(10.dp))
            MTextButton(
                tr("Скопировать отчёт"),
                onClick = { clipboard.setText(AnnotatedString(report)) },
            )
        }
        MTextButton(tr("Обновить"), onClick = { refresh++ })
    }
}
'''
    more_screen.write_text(more_source, encoding="utf-8")
    print("Added Frozen diagnostics entry and crash-report viewer to More screen.")
else:
    print("Frozen diagnostics UI already exists; left unchanged.")

# Fully disable Millida account-code OAuth in the Frozen build.
# Microsoft device-code login and offline nickname accounts remain available.
launch_model = project / "app/src/main/kotlin/net/millida/launcher/LauncherViewModel.kt"
launch_source = launch_model.read_text(encoding="utf-8")
pending_resume = '            withContext(Dispatchers.IO) { container.millidaAuth.pendingLogin() }?.let(::resumeMillidaLogin)\n'
if pending_resume not in launch_source:
    raise SystemExit("Could not find pending Millida login auto-resume")
launch_source = launch_source.replace(pending_resume, "", 1)

login_start = launch_source.index("    fun loginMillida(inline: Boolean = false) {")
microsoft_start = launch_source.index("    /** [inline] keeps the code in the panel that asked for it, as the desktop's account window does, instead of the dialog. */\n    fun loginMicrosoft", login_start)
disabled_login = '''    /** Millida account-code login is intentionally disabled in Frozen. */
    fun loginMillida(inline: Boolean = false) {
        notice(tr("Вход через аккаунт Millida отключён. Используй Microsoft или офлайн-ник."), isError = true)
    }

    /** Legacy Millida login prompts are never resumed by Frozen. */
    private fun resumeMillidaLogin(pending: PendingLogin) = Unit

    /** Millida OAuth is disabled; this guard remains only for legacy UI compatibility. */
    fun claimLoginPage(prompt: LoginPrompt): Boolean = prompt.kind != AccountKind.MILLIDA

'''
launch_source = launch_source[:login_start] + disabled_login + launch_source[microsoft_start:]
old_signin = '''        when (kind) {
            AccountKind.MICROSOFT -> loginMicrosoft()
            AccountKind.MILLIDA, AccountKind.OFFLINE -> loginMillida()
        }
'''
new_signin = '''        when (kind) {
            AccountKind.MICROSOFT -> loginMicrosoft()
            AccountKind.OFFLINE -> notice(tr("Добавь офлайн-ник через меню аккаунтов"))
            AccountKind.MILLIDA -> notice(tr("Вход через аккаунт Millida отключён. Используй Microsoft или офлайн-ник."), isError = true)
        }
'''
if old_signin not in launch_source:
    raise SystemExit("Could not find account sign-in dispatcher")
launch_source = launch_source.replace(old_signin, new_signin, 1)
launch_model.write_text(launch_source, encoding="utf-8")
print("Disabled Millida OAuth code login and pending-login resume; Microsoft and offline game accounts remain.")


# Remove Friends/Party entry points from the Frozen lobby and More screen.
home_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/HomeScreen.kt"
home_source = home_screen.read_text(encoding="utf-8")
home_source = home_source.replace(
    '            onFriends = { model.open(Screen.FRIENDS) },\n',
    '            onFriends = {},\n',
)
home_source = home_source.replace(
    '            party = { LobbyParty(state, model, modeTitle = active?.name) },\n',
    '            party = {},\n',
)
home_source = home_source.replace(
    '                onFriends = { model.open(Screen.FRIENDS) },\n',
    '                onFriends = {},\n',
)
home_source = home_source.replace(
    '                onParty = { model.open(Screen.FRIENDS) },\n',
    '                onParty = {},\n',
)
home_source = home_source.replace(
    '''                onInvite = {
                    model.social.setTab(FriendsTab.INVITE)
                    model.open(Screen.FRIENDS)
                },
''',
    '                onInvite = {},\n',
)
home_source = home_source.replace(
    '''                        is LobbyBanner.Invite -> {
                            model.social.setTab(FriendsTab.INVITE)
                            model.open(Screen.FRIENDS)
                        }
''',
    '                        is LobbyBanner.Invite -> Unit\n',
)
home_screen.write_text(home_source, encoding="utf-8")

more_screen = project / "app/src/main/kotlin/net/millida/launcher/ui/MoreScreen.kt"
more_source = more_screen.read_text(encoding="utf-8")
friends_load = '''    LaunchedEffect(state.millidaSignedIn) {
        val idle = !state.isLoading(Area.FRIENDS) && state.errorOf(Area.FRIENDS) == null
        if (state.millidaSignedIn && state.friends.isEmpty() && idle) model.loadFriends()
    }
'''
if friends_load not in more_source:
    raise SystemExit("Could not find Friends auto-load block in More screen")
more_source = more_source.replace(friends_load, "", 1)
friends_entry = '''    val friends = HubEntry(
        title = tr("Друзья"),
        subtitle = friendsLine(state),
        icon = MIcons.users,
        screen = Screen.FRIENDS,
        badge = state.friendsBadge,
        alert = state.incomingRequests > 0,
    )
'''
if friends_entry not in more_source:
    raise SystemExit("Could not find Friends tile in More screen")
more_source = more_source.replace(friends_entry, "", 1)
more_source = more_source.replace(
    '''        item(key = "more-social") {
            Row(stepIn(), horizontalArrangement = Arrangement.spacedBy(HUB_GAP)) {
                HeroTile(friends, MHeroTone.Wardrobe, open, Modifier.weight(1f))
                HeroTile(servers, MHeroTone.Daily, open, Modifier.weight(1f))
            }
        }
''',
    '''        item(key = "more-social") {
            HeroTile(servers, MHeroTone.Daily, open, stepIn())
        }
''',
    1,
)
friends_helper_start = more_source.find("private fun friendsLine(state: UiState): String {")
if friends_helper_start >= 0:
    helper_end = more_source.find("\n}\n", friends_helper_start)
    if helper_end < 0:
        raise SystemExit("Could not close Friends subtitle helper")
    more_source = more_source[:friends_helper_start] + more_source[helper_end+3:]
more_screen.write_text(more_source, encoding="utf-8")

# Even a legacy/deep link to Friends opens the More page, never the Friends UI.
main_activity = project / "app/src/main/kotlin/net/millida/launcher/MainActivity.kt"
main_source = main_activity.read_text(encoding="utf-8")
old_route = '        Screen.FRIENDS -> FriendsScreen(state, model)\n'
if old_route not in main_source:
    raise SystemExit("Could not find Friends screen route")
main_source = main_source.replace(old_route, '        Screen.FRIENDS -> MoreScreen(state, model)\n', 1)
main_activity.write_text(main_source, encoding="utf-8")

# Remove Friends and Party buttons from the generated Frozen landscape lobby.
wide_lobby = project / "app/src/main/kotlin/net/millida/launcher/ui/home/FrozenWideLobby.kt"
if wide_lobby.exists():
    wide_source = wide_lobby.read_text(encoding="utf-8")
    wide_source = wide_source.replace('                        FrozenSmallAction("Друзья", actions.onFriends)\n', '')
    wide_source = wide_source.replace('                        FrozenSmallAction("Играть с друзьями", actions.onParty)\n', '')
    wide_lobby.write_text(wide_source, encoding="utf-8")
print("Removed Friends and Party navigation from Frozen home and More screens.")


# Compatibility repair: the upstream FrozenPhoneHome declaration may have a
# different whitespace/layout than the first targeted replacement expects.
# Ensure the callback passed by HomeScreen exists in the actual composable.
phone_candidates = list(project.rglob("FrozenPhoneHome.kt"))
if not phone_candidates:
    raise SystemExit("Could not locate FrozenPhoneHome.kt for account callback repair")
phone_fixed = False
for phone_home in phone_candidates:
    phone_source = phone_home.read_text(encoding="utf-8")
    if "onAccounts: () -> Unit" in phone_source:
        phone_fixed = True
        break
    import re
    phone_source, count = re.subn(
        r"(onCharacter\s*:\s*\(\)\s*->\s*Unit\s*,?\s*)(\n\s*\)\s*\{)",
        r"\1    onAccounts: () -> Unit,\2",
        phone_source,
        count=1,
    )
    if count == 1:
        phone_home.write_text(phone_source, encoding="utf-8")
        phone_fixed = True
        break
if not phone_fixed:
    raise SystemExit("Could not add onAccounts callback to FrozenPhoneHome composable")
print("Verified FrozenPhoneHome accepts the account-manager callback used by HomeScreen.")
