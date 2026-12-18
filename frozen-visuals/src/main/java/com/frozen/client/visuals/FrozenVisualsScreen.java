package com.frozen.client.visuals;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;

// Frozen's centered, touch-friendly ice-blue visual control panel.
public final class FrozenVisualsScreen extends Screen {
    private static final String[][] TABS = {
            {"visuals", "screen.frozen_visuals.tab.visuals"},
            {"hud", "screen.frozen_visuals.tab.hud"},
            {"utilities", "screen.frozen_visuals.tab.utilities"},
            {"markers", "screen.frozen_visuals.tab.markers"},
            {"configs", "screen.frozen_visuals.tab.configs"},
            {"binds", "screen.frozen_visuals.tab.binds"},
            {"emotes", "ЭМОЦИИ"}
    };

    private static final String[][] OPTIONS = {
            {"crosshair", "screen.frozen_visuals.crosshair", "visuals"},
            {"ice_trail", "screen.frozen_visuals.ice_trail", "visuals"},
            {"sword_trail", "screen.frozen_visuals.sword_trail", "visuals"},
            {"spray", "screen.frozen_visuals.spray", "visuals"},
            {"jump_circle", "Круг при прыжке", "visuals"},
            {"totem_effect", "Эффект тотема", "visuals"},
            {"hit_color", "Hit Color", "visuals"},
            {"hit_counter", "Hit Counter / Combo", "visuals"},
            {"cooldown_visualizer", "Cooldown Visualizer", "visuals"},
            {"keystrokes", "screen.frozen_visuals.keystrokes", "hud"},
            {"target_hud", "Target HUD", "hud"},
            {"cps", "screen.frozen_visuals.cps", "hud"},
            {"vitals", "screen.frozen_visuals.vitals", "hud"},
            {"armor_hud", "Armor HUD", "hud"},
            {"hunger", "screen.frozen_visuals.hunger", "hud"},
            {"saturation", "screen.frozen_visuals.saturation", "hud"},
            {"ping", "screen.frozen_visuals.ping", "hud"},
            {"effects", "screen.frozen_visuals.effects", "hud"},
            {"coordinates", "screen.frozen_visuals.coordinates", "markers"},
            {"direction", "screen.frozen_visuals.direction", "markers"},
            {"fps_boost", "screen.frozen_visuals.fps_boost", "utilities"},
            {"hud", "screen.frozen_visuals.hud", "configs"}
    };

    private String selectedTab = "visuals";
    private int panelLeft;
    private int panelTop;
    private int panelWidth;
    private int panelHeight;

    public FrozenVisualsScreen() {
        super(Component.translatable("screen.frozen_visuals.title"));
    }

    @Override
    protected void init() {
        clearWidgets();

        // A centered, floating control panel instead of a permanent left sidebar.
        panelWidth = Math.min(620, Math.max(300, this.width - 20));
        panelHeight = Math.min(420, Math.max(290, this.height - 20));
        panelLeft = (this.width - panelWidth) / 2;
        panelTop = (this.height - panelHeight) / 2;

        int sidebarWidth = Math.min(124, Math.max(96, panelWidth / 4));
        int innerLeft = panelLeft + sidebarWidth + 10;
        int innerWidth = panelWidth - sidebarWidth - 22;
        int tabY = panelTop + 66;
        String[] compactTabLabels = {"VISUALS", "HUD", "UTILS", "MARKERS", "CONFIG", "BINDS", "EMOTES"};
        for (int i = 0; i < TABS.length; i++) {
            final String tab = TABS[i][0];
            int y = tabY + i * 27;
            addRenderableWidget(Button.builder(Component.literal(compactTabLabels[i]),
                    button -> { selectedTab = tab; rebuildWidgets(); })
                    .bounds(panelLeft + 9, y, sidebarWidth - 18, 23).build());
        }
        int contentTop = panelTop + 58;

        if (selectedTab.equals("emotes")) {
            int y = contentTop + 4;
            int gapY = 31;
            String[][] dances = {
                    {"Victory", "Танец: Victory"},
                    {"Robot", "Танец: Robot"},
                    {"Funny", "Танец: Funny"},
                    {"Breakdance", "Танец: Breakdance"}
            };
            for (int i = 0; i < dances.length; i++) {
                final String dance = dances[i][0];
                int col = i % 2;
                int row = i / 2;
                addRenderableWidget(Button.builder(Component.literal(dances[i][1]),
                        button -> FrozenVisuals.selectEmote("dance", dance))
                        .bounds(innerLeft + col * (innerWidth / 2 + 3), y + row * gapY, (innerWidth - 6) / 2, 24).build());
            }
            int sprayY = y + 2 * gapY + 8;
            String[][] sprays = {
                    {"Crown", "Спрей: Корона"},
                    {"Snowflake", "Спрей: Снежинка"},
                    {"Skull", "Спрей: Череп"},
                    {"GG", "Спрей: GG"}
            };
            for (int i = 0; i < sprays.length; i++) {
                final String spray = sprays[i][0];
                int col = i % 2;
                int row = i / 2;
                addRenderableWidget(Button.builder(Component.literal(sprays[i][1]),
                        button -> FrozenVisuals.selectEmote("spray", spray))
                        .bounds(innerLeft + col * (innerWidth / 2 + 3), sprayY + row * gapY, (innerWidth - 6) / 2, 24).build());
            }
            addRenderableWidget(Button.builder(Component.literal("Остановить танец"),
                    button -> FrozenVisuals.stopEmote())
                    .bounds(innerLeft, sprayY + 2 * gapY + 5, innerWidth, 23).build());
        }

        if (selectedTab.equals("binds")) {
            int y = contentTop + 2;
            int rowGap = 34;
            addRenderableWidget(Button.builder(Component.translatable("screen.frozen_visuals.preset.pvp"),
                    button -> FrozenVisuals.applyPreset("pvp"))
                    .bounds(innerLeft, y, innerWidth, 25).build());
            addRenderableWidget(Button.builder(Component.translatable("screen.frozen_visuals.preset.minimal"),
                    button -> FrozenVisuals.applyPreset("minimal"))
                    .bounds(innerLeft, y + rowGap, innerWidth, 25).build());
            addRenderableWidget(Button.builder(Component.translatable("screen.frozen_visuals.preset.performance"),
                    button -> FrozenVisuals.applyPreset("performance"))
                    .bounds(innerLeft, y + rowGap * 2, innerWidth, 25).build());
        }

        if (selectedTab.equals("configs")) {
            int themeY = contentTop + 30;
            int themeGap = 6;
            int themeWidth = (innerWidth - themeGap * 2) / 3;
            addRenderableWidget(Button.builder(themeLabel("ice", "screen.frozen_visuals.theme.ice"),
                    button -> { FrozenVisuals.applyTheme("ice"); rebuildWidgets(); })
                    .bounds(innerLeft, themeY, themeWidth, 26).build());
            addRenderableWidget(Button.builder(themeLabel("clean", "screen.frozen_visuals.theme.clean"),
                    button -> { FrozenVisuals.applyTheme("clean"); rebuildWidgets(); })
                    .bounds(innerLeft + themeWidth + themeGap, themeY, themeWidth, 26).build());
            addRenderableWidget(Button.builder(themeLabel("nature", "screen.frozen_visuals.theme.nature"),
                    button -> { FrozenVisuals.applyTheme("nature"); rebuildWidgets(); })
                    .bounds(innerLeft + (themeWidth + themeGap) * 2, themeY, themeWidth, 26).build());
            addRenderableWidget(Button.builder(hudScaleLabel(),
                    button -> { FrozenVisuals.setHudScaleLevel((FrozenVisuals.getHudScaleLevel() + 1) % 3); button.setMessage(hudScaleLabel()); })
                    .bounds(innerLeft, themeY + 34, innerWidth, 25).build());
            addRenderableWidget(Button.builder(Component.literal("Редактор HUD: перетащи блоки"),
                    button -> Minecraft.getInstance().setScreen(new FrozenHudEditorScreen(this)))
                    .bounds(innerLeft, themeY + 68, innerWidth, 25).build());
        }

        List<String[]> visible = new ArrayList<>();
        for (String[] option : OPTIONS) {
            if (option[2].equals(selectedTab)) visible.add(option);
        }
        if (selectedTab.equals("emotes")) visible.clear();
        if (selectedTab.equals("binds")) visible.clear();

        int columns = panelWidth >= 350 ? 2 : 1;
        int gap = 7;
        int rowHeight = 29;
        int buttonWidth = (innerWidth - gap * (columns - 1)) / columns;
        int optionsTop = contentTop;
        for (int i = 0; i < visible.size(); i++) {
            String[] option = visible.get(i);
            String key = option[0];
            String labelKey = option[1];
            int col = i % columns;
            int row = i / columns;
            int x = innerLeft + col * (buttonWidth + gap);
            int y = optionsTop + row * rowHeight;
            addRenderableWidget(Button.builder(toggleText(labelKey, FrozenVisuals.getOption(key)), button -> {
                        boolean next = !FrozenVisuals.getOption(key);
                        FrozenVisuals.setOption(key, next);
                        button.setMessage(toggleText(labelKey, next));
                    })
                    .bounds(x, y, buttonWidth, 24).build());
        }

        addRenderableWidget(Button.builder(Component.translatable("screen.frozen_visuals.done"), button -> onClose())
                .bounds(panelLeft + panelWidth - 94, panelTop + panelHeight - 31, 82, 20).build());
    }

    private static Component hudScaleLabel() {
        String[] labels = {"HUD scale: small", "HUD scale: normal", "HUD scale: large"};
        return Component.literal(labels[FrozenVisuals.getHudScaleLevel()]);
    }

    private static Component themeLabel(String theme, String labelKey) {
        String prefix = FrozenVisuals.getActiveTheme().equals(theme) ? "✓ " : "";
        return Component.literal(prefix).append(Component.translatable(labelKey));
    }

    private static Component toggleText(String labelKey, boolean enabled) {
        return Component.translatable("screen.frozen_visuals.toggle",
                Component.translatable(labelKey),
                Component.translatable(enabled ? "screen.frozen_visuals.on" : "screen.frozen_visuals.off"));
    }

    @Override
    public void renderBackground(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        // Frozen draws its own dim overlay; skip vanilla blur to avoid the 1.21.11 double-blur crash.
    }

    @Override
    protected void renderBlurredBackground(GuiGraphics graphics) {
        // Minecraft 1.21.11 applies blur through this separate hook.
        // Keep it disabled for this custom panel to prevent the duplicate-blur crash.
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        // Do not call renderBackground: Minecraft 1.21.11 already applies the screen blur,
        // and calling it here can trigger 'Can only blur once per frame'.

        // Dim the world and draw a centered ice-blue glass-style panel.
        graphics.fill(0, 0, this.width, this.height, 0x99030B18);
        graphics.fill(panelLeft - 1, panelTop - 1, panelLeft + panelWidth + 1,
                panelTop + panelHeight + 1, 0xFF39CFFF);
        graphics.fill(panelLeft, panelTop, panelLeft + panelWidth, panelTop + panelHeight, 0xF00B192B);
        graphics.fill(panelLeft + 1, panelTop + 1, panelLeft + panelWidth - 1,
                panelTop + 3, 0xFF79DFFF);
        int sidebarWidth = Math.min(124, Math.max(96, panelWidth / 4));
        graphics.fill(panelLeft + 1, panelTop + 39, panelLeft + sidebarWidth,
                panelTop + panelHeight - 2, 0xE6061425);
        graphics.fill(panelLeft + sidebarWidth, panelTop + 39,
                panelLeft + sidebarWidth + 1, panelTop + panelHeight - 2, 0xFF245477);
        graphics.fill(panelLeft + 10, panelTop + 38, panelLeft + panelWidth - 10,
                panelTop + 39, 0xFF245477);
        graphics.drawString(font, Component.literal("❄ FROZEN"),
                panelLeft + 16, panelTop + 11, 0xFF8BE5FF);
        graphics.drawString(font, Component.literal("VISUAL CLIENT"),
                panelLeft + 16, panelTop + 24, 0xFFB8D9EA);
        graphics.drawString(font, Component.literal("MODULES"),
                panelLeft + 12, panelTop + 45, 0xFF65CFF5);
        int selectedIndex = 0;
        for (int i = 0; i < TABS.length; i++) if (TABS[i][0].equals(selectedTab)) selectedIndex = i;
        int selectedY = panelTop + 66 + selectedIndex * 27;
        graphics.fill(panelLeft + 7, selectedY, panelLeft + sidebarWidth - 7, selectedY + 23, 0xAA14506B);
        graphics.fill(panelLeft + 7, selectedY, panelLeft + 10, selectedY + 23, 0xFF79DFFF);
        graphics.drawString(font, Component.literal(selectedTab.toUpperCase(java.util.Locale.ROOT)),
                panelLeft + sidebarWidth + 14, panelTop + 45, 0xFF8BE5FF);

        if (selectedTab.equals("emotes")) {
            String kind = "spray".equals(FrozenVisuals.getSelectedEmoteType()) ? "Спрей" : "Танец";
            String state = "spray".equals(FrozenVisuals.getSelectedEmoteType())
                    ? "локальный эффект частиц"
                    : (FrozenVisuals.isEmotePlaying() ? "выбран (движение модели ещё в разработке)" : "не активен");
            graphics.drawCenteredString(font,
                    Component.literal("Выбрано: " + kind + " — " + FrozenVisuals.getSelectedEmote()),
                    this.width / 2, panelTop + panelHeight - 54, 0xFFB8EFFF);
            graphics.drawCenteredString(font, Component.literal("Статус: " + state),
                    this.width / 2, panelTop + panelHeight - 43, 0xFFB8D9EA);
        }

        // The overridden renderBackground is intentionally empty, so vanilla widgets
        // can be rendered safely without requesting a second blur pass.
        super.render(graphics, mouseX, mouseY, partialTick);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
