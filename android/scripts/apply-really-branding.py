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
print("Applied REALLY CLIENT label, unique application ID, and Ice Blue default accent.")
