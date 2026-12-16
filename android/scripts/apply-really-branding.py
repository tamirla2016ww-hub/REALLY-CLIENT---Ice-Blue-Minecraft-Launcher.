from pathlib import Path

project = Path(__file__).resolve().parents[2] / "millida-source"
if not (project / "settings.gradle.kts").is_file():
    raise SystemExit("Millida source checkout is missing; expected millida-source/settings.gradle.kts")

strings = project / "app/src/main/res/values/strings.xml"
strings.write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
    '    <string name="app_name">REALLY CLIENT</string>\n'
    '</resources>\n',
    encoding="utf-8",
)

theme = project / "app/src/main/kotlin/net/millida/launcher/ui/Theme.kt"
source = theme.read_text(encoding="utf-8")
old = 'accentId: String = "green"'
if old not in source:
    raise SystemExit("Could not find the default accent setting in Millida Theme.kt")
theme.write_text(source.replace(old, 'accentId: String = "blue"', 1), encoding="utf-8")

gradle = project / "app/build.gradle.kts"
source = gradle.read_text(encoding="utf-8")
old = 'applicationId = "net.millida.launcher"'
if old not in source:
    raise SystemExit("Could not find the Android applicationId in app/build.gradle.kts")
gradle.write_text(source.replace(old, 'applicationId = "com.reallyclient.launcher"', 1), encoding="utf-8")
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

glyph = project / "app/src/main/res/drawable/ic_launcher_glyph.xml"
glyph.write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
    '    android:width="108dp" android:height="108dp"\n'
    '    android:viewportWidth="108" android:viewportHeight="108">\n'
    '    <path android:fillColor="#FFFFFFFF" android:pathData="'
    'M24,20h16v68H24z M40,20h32v14H40z M72,34h12v24H72z '
    'M40,48h32v14H40z M54,62h17v13H54z M67,72h17v16H67z" />\n'
    '</vector>\n',
    encoding="utf-8",
)
# Replace the upstream wordmark in the actual launcher UI, not only the Android app label.
brand_mark = project / "app/src/main/kotlin/net/millida/launcher/ui/BrandMark.kt"
brand_source = brand_mark.read_text(encoding="utf-8")
brand_source = brand_source.replace('contentDescription = "Millida"', 'contentDescription = "REALLY CLIENT"')
brand_source = brand_source.replace('append("MILLIDA")', 'append("REALLY CLIENT")')
brand_mark.write_text(brand_source, encoding="utf-8")

# Localized UI resources can contain the product name too. Update only translation
# assets; keep package names, deep links, upstream attribution and license notices intact.
translations = project / "app/src/main/assets/i18n"
if translations.is_dir():
    for translation in translations.glob("*.json"):
        text = translation.read_text(encoding="utf-8")
        updated = re.sub(r"(?i)\\bMillida\\b", "REALLY CLIENT", text)
        if updated != text:
            translation.write_text(updated, encoding="utf-8")

print("Applied REALLY CLIENT branding to the app label, in-app wordmark, translations, application ID, Ice Blue accent, and launcher icon.")
