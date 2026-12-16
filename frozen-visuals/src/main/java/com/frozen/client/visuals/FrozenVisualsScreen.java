package com.frozen.client.visuals;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;

public final class FrozenVisualsScreen extends Screen {
    private static final String[][] OPTIONS = {
            {"hud", "screen.frozen_visuals.hud"},
            {"crosshair", "screen.frozen_visuals.crosshair"},
            {"keystrokes", "screen.frozen_visuals.keystrokes"},
            {"cps", "screen.frozen_visuals.cps"},
            {"vitals", "screen.frozen_visuals.vitals"},
            {"coordinates", "screen.frozen_visuals.coordinates"},
            {"direction", "screen.frozen_visuals.direction"},
            {"hunger", "screen.frozen_visuals.hunger"},
            {"saturation", "screen.frozen_visuals.saturation"},
            {"ping", "screen.frozen_visuals.ping"},
            {"effects", "screen.frozen_visuals.effects"}
    };

    public FrozenVisualsScreen() {
        super(Component.translatable("screen.frozen_visuals.title"));
    }

    @Override
    protected void init() {
        int left = this.width / 2 - 153;
        int right = this.width / 2 + 7;
        int top = 48;
        for (int i = 0; i < OPTIONS.length; i++) {
            final String key = OPTIONS[i][0];
            final String labelKey = OPTIONS[i][1];
            int x = (i % 2 == 0) ? left : right;
            int y = top + (i / 2) * 25;
            addRenderableWidget(makeToggle(key, labelKey, x, y));
        }
        addRenderableWidget(Button.builder(Component.translatable("screen.frozen_visuals.done"), button -> onClose())
                .bounds(this.width / 2 - 75, this.height - 30, 150, 20)
                .build());
    }

    private Button makeToggle(String key, String labelKey, int x, int y) {
        return Button.builder(toggleText(labelKey, FrozenVisuals.getOption(key)), button -> {
                    boolean next = !FrozenVisuals.getOption(key);
                    FrozenVisuals.setOption(key, next);
                    button.setMessage(toggleText(labelKey, next));
                })
                .bounds(x, y, 146, 20)
                .build();
    }

    private static Component toggleText(String labelKey, boolean enabled) {
        return Component.translatable("screen.frozen_visuals.toggle",
                Component.translatable(labelKey),
                Component.translatable(enabled ? "screen.frozen_visuals.on" : "screen.frozen_visuals.off"));
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        renderBackground(graphics, mouseX, mouseY, partialTick);
        super.render(graphics, mouseX, mouseY, partialTick);
        graphics.drawCenteredString(font, Component.translatable("screen.frozen_visuals.title"),
                width / 2, 20, 0xFF79DFFF);
        graphics.drawCenteredString(font, Component.translatable("screen.frozen_visuals.hint"),
                width / 2, 34, 0xFFB8DDF2);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
