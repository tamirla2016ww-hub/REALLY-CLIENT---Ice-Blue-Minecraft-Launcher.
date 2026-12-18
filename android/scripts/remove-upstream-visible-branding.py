from pathlib import Path
import json
import re

project = Path("millida-source")
if not (project / "settings.gradle.kts").is_file():
    raise SystemExit("Android engine checkout is missing")

# Replace the old product name only inside visible Kotlin string literals.
# Package names, class names, APIs, identifiers, and functional code stay intact.
ui_root = project / "app/src/main/kotlin/net/millida/launcher/ui"
literal = re.compile(r'"""[\s\S]*?"""|"(?:\\.|[^"\\])*"')
brand = re.compile(r"\bMillida\b", re.IGNORECASE)
changed_sources = 0
for source_file in ui_root.rglob("*.kt"):
    original = source_file.read_text(encoding="utf-8")
    updated = literal.sub(lambda match: brand.sub("Frozen", match.group(0)), original)
    if updated != original:
        source_file.write_text(updated, encoding="utf-8")
        changed_sources += 1

# Localized JSON strings are display content, so update their values without
# changing keys used by the application.
translations = project / "app/src/main/assets/i18n"
changed_translations = 0
if translations.is_dir():
    for translation in translations.glob("*.json"):
        original = translation.read_text(encoding="utf-8")
        data = json.loads(original)
        def update_values(value):
            if isinstance(value, dict):
                return {key: update_values(item) for key, item in value.items()}
            if isinstance(value, list):
                return [update_values(item) for item in value]
            if isinstance(value, str):
                return brand.sub("Frozen", value)
            return value
        updated_data = update_values(data)
        updated = json.dumps(updated_data, ensure_ascii=False, indent=2) + "\n"
        if updated != original:
            translation.write_text(updated, encoding="utf-8")
            changed_translations += 1

# Android string resources and user-visible accessibility labels.
import xml.etree.ElementTree as ET
changed_xml = 0
res_root = project / "app/src/main/res"
visible_attributes = {
    "label", "contentDescription", "title", "summary", "text", "hint", "description"
}
for xml_file in res_root.rglob("*.xml"):
    try:
        tree = ET.parse(xml_file)
    except ET.ParseError:
        continue
    changed = False
    for element in tree.iter():
        if element.text:
            updated_text = brand.sub("Frozen", element.text)
            if updated_text != element.text:
                element.text = updated_text
                changed = True
        for key, value in list(element.attrib.items()):
            local_key = key.rsplit("}", 1)[-1]
            if local_key in visible_attributes:
                updated_value = brand.sub("Frozen", value)
                if updated_value != value:
                    element.set(key, updated_value)
                    changed = True
    if changed:
        tree.write(xml_file, encoding="utf-8", xml_declaration=True)
        changed_xml += 1

# Keep the Frozen icon and wordmark as the visible brand entry points.
# The app/package namespace and upstream license notices are deliberately kept:
# they are implementation/attribution, not launcher branding.
app_label = res_root / "values/strings.xml"
if app_label.is_file():
    text = app_label.read_text(encoding="utf-8")
    if 'name="app_name">Frozen<' not in text:
        text = re.sub(
            r'(<string\s+name="app_name"[^>]*>).*?(</string>)',
            r'\1Frozen\2',
            text,
            count=1,
            flags=re.DOTALL,
        )
        app_label.write_text(text, encoding="utf-8")

# Fail the build if the visible UI still contains the old product name in a
# Kotlin string literal, Android visible resource, or localized display value.
remaining = []
for source_file in ui_root.rglob("*.kt"):
    content = source_file.read_text(encoding="utf-8")
    for match in literal.finditer(content):
        if brand.search(match.group(0)):
            remaining.append(f"{source_file}: {match.group(0)[:100]}")
for xml_file in res_root.rglob("*.xml"):
    content = xml_file.read_text(encoding="utf-8")
    if re.search(r'(?i)(?:android:label|contentDescription|<string\b[^>]*>)[^<]*\bMillida\b', content):
        remaining.append(str(xml_file))
if remaining:
    raise SystemExit("Old visible branding remains:\n" + "\n".join(remaining[:30]))

print(
    "Frozen visual cleanup complete: "
    f"{changed_sources} Kotlin UI files, {changed_xml} Android resource XML files, "
    f"{changed_translations} translation files updated. "
    "Launcher logic, package identifiers, account flows, profile handling, and Minecraft engine APIs were not renamed."
)
