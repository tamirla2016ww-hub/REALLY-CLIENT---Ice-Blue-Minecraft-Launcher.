package com.frozen.client.visuals;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;

public final class FrozenVisualsScreen extends Screen {
    private static final String[][] TABS = {
            {"visuals", "screen.frozen_visuals.tab.visuals"},
            {"hud", "screen.frozen_visuals.tab.hud"},
            {"utilities", "screen.frozen_visuals.tab.utilities"},
            {"markers", "screen.frozen_visuals.tab.markers"},
            {"configs", "screen.frozen_visuals.tab.configs"}
    };

    private static final String[][] OPTIONS = {
            {"crosshair", "screen.frozen_visuals.crosshair", "visuals"},
            {"keystrokes", "screen.frozen_visuals.keystrokes", "hud"},
            {"cps", "screen.frozen_visuals.cps", "hud"},
            {"vitals", "screen.frozen_visuals.vitals", "hud"},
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

    public FrozenVisualsScreen() {
        super(Component.translatable("screen.frozen_visuals.title"));
    }

    @Override
    protected void init() {
        clearWidgets();
        int margin = 10;
        int sidebarWidth = Math.max(76, Math.min(112, this.width / 4));
        int contentLeft = margin + sidebarWidth + 10;
        int contentWidth = Math.max(100, this.width - contentLeft - margin);
        int top = 48;

        for (int i = 0; i < TABS.length; i++) {
            final String tab = TABS[i][0];
            int y = top + i * 30;
            addRenderableWidget(Button.builder(
                    Component.translatable(TABS[i][1]),
                    button -> { selectedTab = tab; rebuildWidgets(); })
                    .bounds(margin, y, sidebarWidth, 25).build());
        }

        List<String[]> visible = new ArrayList<>();
        for (String[] option : OPTIONS) {
            if (option[2].equals(selectedTab)) visible.add(option);
        }

        int rowHeight = Math.min(30, Math.max(22, (this.height - 92) / Math.max(1, visible.size())));
        int buttonHeight = Math.min(26, rowHeight - 2);
        for (int i = 0; i < visible.size(); i++) {
            String[] option = visible.get(i);
            String key = option[0];
            String labelKey = option[1];
            int y = top + i * rowHeight;
            addRenderableWidget(Button.builder(toggleText(labelKey, FrozenVisuals.getOption(key)), button -> {
                        boolean next = !FrozenVisuals.getOption(key);
                        FrozenVisuals.setOption(key, next);
                        button.setMessage(toggleText(labelKey, next));
                    })
                    .bounds(contentLeft, y, contentWidth, buttonHeight).build());
        }

        addRenderableWidget(Button.builder(Component.translatable("screen.frozen_visuals.done"), button -> onClose())
                .bounds(this.width - margin - 90, this.height - 30, 90, 20).build());
    }

    private static Component toggleText(String labelKey, boolean enabled) {
        return Component.translatable("screen.frozen_visuals.toggle",
                Component.translatable(labelKey),
                Component.translatable(enabled ? "screen.frozen_visuals.on" : "screen.frozen_visuals.off"));
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        renderBackground(graphics, mouseX, mouseY, partialTick);
        int sidebarWidth = Math.max(76, Math.min(112, this.width / 4));
        graphics.fill(0, 0, this.width, this.height, 0xD9061428);
        graphics.fill(0, 0, sidebarWidth + 20, this.height, 0xD90A2342);
        graphics.fill(sidebarWidth + 20, 0, sidebarWidth + 21, this.height, 0xFF36CFFF);
        graphics.drawString(font, Component.literal("❄ FROZEN"), 12, 13, 0xFF79DFFF, false);
        graphics.drawString(font, Component.translatable("screen.frozen_visuals.title"),
                sidebarWidth + 32, 16, 0xFFEAFBFF, false);
        graphics.drawString(font, Component.translatable("screen.frozen_visuals.hint"),
                sidebarWidth + 32, 30, 0xFF9DC8E4, false);
        super.render(graphics, mouseX, mouseY, partialTick);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
