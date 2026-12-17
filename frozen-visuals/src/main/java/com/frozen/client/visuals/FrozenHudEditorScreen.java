package com.frozen.client.visuals;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

public final class FrozenHudEditorScreen extends Screen {
    private final Screen parent;
    private int hudX, hudY, listX, listY;
    private int dragTarget, dragOffsetX, dragOffsetY;

    public FrozenHudEditorScreen(Screen parent) {
        super(Component.literal("Frozen HUD Editor"));
        this.parent = parent;
        int[] p = FrozenVisuals.getEditorPositions();
        hudX = p[0]; hudY = p[1]; listX = p[2]; listY = p[3];
    }

    @Override protected void init() {
        if (listX == 0) listX = Math.max(8, width - 145);
    }

    @Override public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        // Intentionally no-op: this editor uses a custom overlay and must not trigger vanilla blur.
    }

    @Override public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        // Draw our own dim overlay; avoid vanilla blur, which can be requested twice per frame on 1.21.11.
        g.fill(0, 0, width, height, 0x99030B18);
        g.drawCenteredString(font, "FROZEN HUD EDITOR", width / 2, 12, 0xFF8BE5FF);
        g.drawCenteredString(font, "ПРЕДПРОСМОТР · Перетащи блоки пальцем или мышью · Закрой для сохранения", width / 2, 26, 0xFFEAF9FF);
        g.fill(hudX - 2, hudY - 2, hudX + 154, hudY + 78, 0xFF39CFFF);
        g.fill(hudX, hudY, hudX + 150, hudY + 76, 0xB8102238);
        g.fill(hudX, hudY, hudX + 150, hudY + 2, 0xFF79DFFF);
        g.drawString(font, "FROZEN     FPS --", hudX + 7, hudY + 7, 0xFF8BE5FF, false);
        g.drawString(font, "W  A  S  D", hudX + 7, hudY + 23, 0xFFFFFFFF, false);
        g.drawString(font, "CPS L:-- R:--", hudX + 7, hudY + 37, 0xFFFFFFFF, false);
        g.drawString(font, "HP --  ARM --", hudX + 7, hudY + 51, 0xFFFFFFFF, false);
        g.fill(listX - 2, listY - 2, listX + 128, listY + 49, 0xFF39CFFF);
        g.fill(listX, listY, listX + 124, listY + 45, 0xA90B192B);
        g.fill(listX + 122, listY, listX + 124, listY + 45, 0xFF79DFFF);
        g.drawString(font, "HUD", listX + 6, listY + 5, 0xFFEAF9FF, false);
        g.drawString(font, "CROSSHAIR", listX + 6, listY + 17, 0xFFEAF9FF, false);
        g.drawString(font, "PLAYER TRAIL", listX + 6, listY + 29, 0xFFEAF9FF, false);
        super.render(g, mouseX, mouseY, partialTick);
    }

    @Override public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        double x = event.x(), y = event.y();
        if (event.button() == 0 && inside(x, y, hudX - 2, hudY - 2, 156, 80)) {
            dragTarget = 1; dragOffsetX = (int) x - hudX; dragOffsetY = (int) y - hudY; return true;
        }
        if (event.button() == 0 && inside(x, y, listX - 2, listY - 2, 132, 53)) {
            dragTarget = 2; dragOffsetX = (int) x - listX; dragOffsetY = (int) y - listY; return true;
        }
        return super.mouseClicked(event, doubleClick);
    }

    @Override public boolean mouseDragged(MouseButtonEvent event, double x, double y) {
        if (event.button() == 0 && dragTarget != 0) {
            int nx = (int) x - dragOffsetX, ny = (int) y - dragOffsetY;
            if (dragTarget == 1) { hudX = clamp(nx, 0, width - 156); hudY = clamp(ny, 0, height - 80); }
            else { listX = clamp(nx, 0, width - 132); listY = clamp(ny, 0, height - 53); }
            return true;
        }
        return super.mouseDragged(event, x, y);
    }

    @Override public boolean mouseReleased(MouseButtonEvent event) {
        if (event.button() == 0) { dragTarget = 0; return true; }
        return super.mouseReleased(event);
    }

    private static boolean inside(double x, double y, int l, int t, int w, int h) {
        return x >= l && x <= l + w && y >= t && y <= t + h;
    }
    private static int clamp(int v, int min, int max) { return Math.min(Math.max(v, min), Math.max(min, max)); }

    @Override public void onClose() {
        FrozenVisuals.setEditorPositions(hudX, hudY, listX, listY);
        minecraft.setScreen(parent);
    }
    @Override public boolean isPauseScreen() { return false; }
}
// Touch input uses Minecraft 1.21.11 MouseButtonEvent callbacks.
