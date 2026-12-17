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
