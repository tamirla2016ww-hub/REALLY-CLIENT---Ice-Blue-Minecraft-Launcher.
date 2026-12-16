package com.frozen.client.visuals;

import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.Identifier;

public final class FrozenVisuals implements ClientModInitializer {
    private static final int ICE = 0xFF79DFFF;
    private static final int PANEL = 0xB8102238;
    private static boolean hudEnabled = true;
    private static boolean crosshairEnabled = true;

    private static KeyMapping toggleHud;
    private static KeyMapping toggleCrosshair;

    @Override
    public void onInitializeClient() {
        KeyMapping.Category category = KeyMapping.Category.register(
                Identifier.fromNamespaceAndPath("frozen_visuals", "visuals")
        );

        toggleHud = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_hud",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_F8,
                category
        ));
        toggleCrosshair = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_crosshair",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_F7,
                category
        ));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (toggleHud.consumeClick()) hudEnabled = !hudEnabled;
            while (toggleCrosshair.consumeClick()) crosshairEnabled = !crosshairEnabled;
        });

        HudElementRegistry.attachElementBefore(
                net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements.CHAT,
                Identifier.fromNamespaceAndPath("frozen_visuals", "keystrokes"),
                FrozenVisuals::renderHud
        );
        HudElementRegistry.replaceElement(
                net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements.CROSSHAIR,
                ignored -> FrozenVisuals::renderCrosshair
        );
    }

    private static void renderHud(GuiGraphics graphics, net.minecraft.client.DeltaTracker tickCounter) {
        Minecraft client = Minecraft.getInstance();
        if (!hudEnabled || client.player == null || client.options.hideGui) return;

        int x = 8;
        int y = 8;
        graphics.fill(x, y, x + 112, y + 48, PANEL);
        graphics.fill(x, y, x + 112, y + 2, ICE);
        graphics.drawString(client.font, "FROZEN", x + 7, y + 6, ICE, true);
        graphics.drawString(client.font, "FPS " + client.getFps(), x + 68, y + 6, 0xFFFFFFFF, true);

        drawKey(graphics, client, "W", x + 46, y + 19, client.options.keyUp.isDown());
        drawKey(graphics, client, "A", x + 23, y + 31, client.options.keyLeft.isDown());
        drawKey(graphics, client, "S", x + 46, y + 31, client.options.keyDown.isDown());
        drawKey(graphics, client, "D", x + 69, y + 31, client.options.keyRight.isDown());
    }

    private static void drawKey(GuiGraphics graphics, Minecraft client, String label, int x, int y, boolean down) {
        int fill = down ? 0xFF176A91 : 0xFF20364D;
        graphics.fill(x, y, x + 20, y + 10, fill);
        graphics.drawString(client.font, label, x + 7, y + 1, down ? 0xFFFFFFFF : ICE, false);
    }

    private static void renderCrosshair(GuiGraphics graphics, net.minecraft.client.DeltaTracker tickCounter) {
        Minecraft client = Minecraft.getInstance();
        if (!crosshairEnabled || client.player == null || client.options.hideGui
                || client.options.getCameraType().isFirstPerson() == false) return;

        int cx = client.getWindow().getGuiScaledWidth() / 2;
        int cy = client.getWindow().getGuiScaledHeight() / 2;
        graphics.fill(cx - 1, cy - 5, cx + 1, cy - 2, ICE);
        graphics.fill(cx - 1, cy + 2, cx + 1, cy + 5, ICE);
        graphics.fill(cx - 5, cy - 1, cx - 2, cy + 1, ICE);
        graphics.fill(cx + 2, cy - 1, cx + 5, cy + 1, ICE);
        graphics.fill(cx - 1, cy - 1, cx + 1, cy + 1, 0xFFFFFFFF);
    }
}
