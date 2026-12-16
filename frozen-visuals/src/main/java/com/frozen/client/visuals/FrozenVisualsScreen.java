package com.frozen.client.visuals;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;

public final class FrozenVisualsScreen extends Screen {
    private static final String[][] OPTIONS = {
            {"hud", "Frozen HUD"},
            {"crosshair", "Ice Crosshair"},
            {"keystrokes", "Keystrokes"},
            {"cps", "CPS Counter"},
            {"vitals", "Health / Armor"},
            {"coordinates", "Coordinates"},
            {"direction", "Direction"},
            {"hunger", "Hunger"},
            {"saturation", "Saturation"},
            {"ping", "Ping"},
            {"effects", "Status Effects"}
    };

    public FrozenVisualsScreen() {
        super(Component.literal("FROZEN VISUALS"));
    }

    @Override
    protected void init() {
        int left = this.width / 2 - 153;
        int right = this.width / 2 + 7;
        int top = 48;
        for (int i = 0; i < OPTIONS.length; i++) {
            final String key = OPTIONS[i][0];
            final String label = OPTIONS[i][1];
            int x = (i % 2 == 0) ? left : right;
            int y = top + (i / 2) * 25;
            addRenderableWidget(makeToggle(key, label, x, y));
        }
        addRenderableWidget(Button.builder(Component.literal("Done"), button -> onClose())
                .bounds(this.width / 2 - 75, this.height - 30, 150, 20)
                .build());
    }

    private Button makeToggle(String key, String label, int x, int y) {
        return Button.builder(toggleText(label, FrozenVisuals.getOption(key)), button -> {
                    boolean next = !FrozenVisuals.getOption(key);
                    FrozenVisuals.setOption(key, next);
                    button.setMessage(toggleText(label, next));
                })
                .bounds(x, y, 146, 20)
                .build();
    }

    private static Component toggleText(String label, boolean enabled) {
        return Component.literal(label + ": " + (enabled ? "ON" : "OFF"));
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        renderBackground(graphics, mouseX, mouseY, partialTick);
        super.render(graphics, mouseX, mouseY, partialTick);
        graphics.drawCenteredString(font, "FROZEN VISUALS", width / 2, 20, 0xFF79DFFF);
        graphics.drawCenteredString(font, "Press G to open this menu", width / 2, 34, 0xFFB8DDF2);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
