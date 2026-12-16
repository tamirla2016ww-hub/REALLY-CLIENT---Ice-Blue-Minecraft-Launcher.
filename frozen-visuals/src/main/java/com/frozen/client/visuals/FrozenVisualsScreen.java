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
            {"effects", "screen.frozen_visuals.effects"},
            {"fps_boost", "screen.frozen_visuals.fps_boost"}
    };

    public FrozenVisualsScreen() {
        super(Component.translatable("screen.frozen_visuals.title"));
    }

    @Override
    protected void init() {
        int columns = this.width >= 320 ? 2 : 1;
        int gap = columns == 2 ? 8 : 0;
        int buttonWidth = columns == 2
                ? Math.min(146, (this.width - 24 - gap) / 2)
                : Math.min(220, this.width - 24);
        int totalWidth = columns * buttonWidth + (columns - 1) * gap;
        int left = (this.width - totalWidth) / 2;
        int top = 38;
        int rowCount = (OPTIONS.length + columns - 1) / columns;
        int availableRowsHeight = Math.max(78, this.height - top - 28);
        int rowHeight = Math.min(21, availableRowsHeight / rowCount);

        for (int i = 0; i < OPTIONS.length; i++) {
            final String key = OPTIONS[i][0];
            final String labelKey = OPTIONS[i][1];
            int column = i % columns;
            int row = i / columns;
            int x = left + column * (buttonWidth + gap);
            int y = top + row * rowHeight;
            addRenderableWidget(makeToggle(key, labelKey, x, y, buttonWidth, rowHeight - 1));
        }

        addRenderableWidget(Button.builder(Component.translatable("screen.frozen_visuals.done"), button -> onClose())
                .bounds(this.width / 2 - 65, this.height - 22, 130, 20)
                .build());
    }

    private Button makeToggle(String key, String labelKey, int x, int y, int buttonWidth, int buttonHeight) {
        return Button.builder(toggleText(labelKey, FrozenVisuals.getOption(key)), button -> {
                    boolean next = !FrozenVisuals.getOption(key);
                    FrozenVisuals.setOption(key, next);
                    button.setMessage(toggleText(labelKey, next));
                })
                .bounds(x, y, buttonWidth, buttonHeight)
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
                width / 2, 12, 0xFF79DFFF);
        graphics.drawCenteredString(font, Component.translatable("screen.frozen_visuals.hint"),
                width / 2, 25, 0xFFB8DDF2);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
