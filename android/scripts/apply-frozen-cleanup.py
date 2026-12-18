from pathlib import Path

root = Path(__file__).resolve().parents[2] / "millida-source"
if not (root / "settings.gradle.kts").is_file():
    raise SystemExit("Millida source checkout is missing")

def patch(rel, old, new, label, required=True):
    path = root / rel
    source = path.read_text(encoding="utf-8")
    if old not in source:
        if required:
            raise SystemExit(f"Could not find {label} in {rel}")
        print(f"Skipped optional patch: {label}")
        return
    path.write_text(source.replace(old, new, 1), encoding="utf-8")
    print(f"Applied: {label}")

home = "app/src/main/kotlin/net/millida/launcher/ui/HomeScreen.kt"
home_path = root / home
home_text = home_path.read_text(encoding="utf-8")
if "import androidx.compose.foundation.layout.fillMaxSize" not in home_text:
    home_text = home_text.replace(
        "import androidx.compose.foundation.layout.fillMaxWidth\n",
        "import androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.fillMaxSize\n",
        1,
    )
    home_path.write_text(home_text, encoding="utf-8")
# The landscape library should show the user's builds only, not promoted servers,
# rotating event cards, paid packs or advertising shelves.
patch(home,
'''            shelves()
            servers()
            sections()
''',
'''            shelves()
''',
"remove promoted server and event shelves from library")
# Do not open the shop automatically from a daily reward/calendar prompt.
patch(home,
'''    // The New Year calendar opens by itself once a day while it holds a reward (desktop calendarAuto).
    LaunchedEffect(shop.daily.data) {
        kotlinx.coroutines.delay(1_800)
        if (model.shop.calendarDue()) {
            model.open(Screen.SHOP)
            model.shop.focusPass()
        }
    }
''',
"",
"disable automatic shop popup", required=False)
# Shop callbacks in the wide lobby become inert; shop entry points are removed below.
patch(home, 'onShop = { model.open(Screen.SHOP) },', 'onShop = {},', "disable lobby shop action", required=False)
patch(home, 'onChest = { model.open(Screen.SHOP) },', 'onChest = {},', "disable lobby chest shop action", required=False)
patch(home, 'shopAlert = shop.badge > 0,', 'shopAlert = false,', "hide shop alert in lobby", required=False)
patch(home, 'banners = banners,', 'banners = emptyList(),', "remove rotating lobby promo banners", required=False)

# The generated Frozen wide dashboard had a decorative quick-access card containing
# the Store shortcut. Remove that entire card instead of leaving an empty panel.
wide_home = root / "app/src/main/kotlin/net/millida/launcher/ui/home/FrozenWideLobby.kt"
if wide_home.is_file():
    wide_text = wide_home.read_text(encoding="utf-8")
    promo_card = '''                    FrozenPanel(Modifier.weight(1f)) {
                        Text("БЫСТРЫЙ ДОСТУП", color = FrozenText, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                        FrozenSmallAction("Друзья", actions.onFriends)
                        FrozenSmallAction("Магазин", actions.onShop)
                        FrozenSmallAction("Играть с друзьями", actions.onParty)
                    }
'''
    if promo_card in wide_text:
        wide_home.write_text(wide_text.replace(promo_card, "", 1), encoding="utf-8")
        print("Removed Store and social quick-access card from Frozen wide dashboard.")
    else:
        print("No generated quick-access store card found; lobby tile removal still applies.")

tiles = "app/src/main/kotlin/net/millida/launcher/ui/home/HubTiles.kt"
patch(tiles,
'''    return listOf(
        HubTileSpec(shop, MHeroTone.Shop, TileArt.SHOP, TourTarget.SHOP, onShop),
        HubTileSpec(wardrobe, MHeroTone.Wardrobe, TileArt.WARDROBE, TourTarget.WARDROBE) {
''',
'''    return listOf(
        HubTileSpec(wardrobe, MHeroTone.Wardrobe, TileArt.WARDROBE, TourTarget.WARDROBE) {
''',
"remove shop tile from lobby", required=False)

wide = "app/src/main/kotlin/net/millida/launcher/ui/home/WideLobby.kt"
patch(wide, '                if (chest) ChestButton(actions.onChest)\n', '',
      "remove chest/shop button below Play", required=False)

# Keep the library page's vertical list constrained to the available screen area,
# so LazyColumn can receive swipe gestures on shorter Android displays.
patch(home,
'''        MScreen(
            modifier = modifier.then(tourScroll.listView.modifier),
''',
'''        MScreen(
            modifier = modifier.fillMaxSize().then(tourScroll.listView.modifier),
''',
"allow full-height scrollable library", required=False)

print("Frozen cleanup patches complete.")
