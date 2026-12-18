package com.frozen.client.visuals;

import com.mojang.blaze3d.platform.InputConstants;
import java.util.ArrayDeque;
import java.util.Deque;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.item.Items;
import net.minecraft.client.CloudStatus;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.Identifier;

public final class FrozenVisuals implements ClientModInitializer {
    private static int ICE = 0xFF79DFFF;
    private static int PANEL = 0xB8102238;
    private static String activeTheme = "ice";
    private static int hudScaleLevel = 1;
    private static int hudX = 8, hudY = 8, arrayListX = 0, arrayListY = 8;
    private static final float[] HUD_SCALES = {0.75f, 1.0f, 1.25f};
    private static final long CPS_WINDOW_MS = 1_000L;
    private static boolean hudEnabled = true;
    private static boolean targetHudEnabled = true;
    private static boolean crosshairEnabled = true;
    private static boolean cpsEnabled = true;
    private static boolean vitalsEnabled = true;
    private static boolean armorHudEnabled = true;
    private static boolean keystrokesEnabled = true;
    private static boolean coordinatesEnabled = true;
    private static boolean directionEnabled = true;
    private static boolean hungerEnabled = true;
    private static boolean saturationEnabled = true;
    private static boolean pingEnabled = true;
    private static boolean effectsEnabled = true;
    private static boolean iceTrailEnabled = true;
    private static boolean swordTrailEnabled = true;
    private static boolean sprayEnabled = true;
    private static boolean arrayListEnabled = true;
    private static int cosmeticTick;
    private static double lastPlayerX;
    private static double lastPlayerY;
    private static double lastPlayerZ;
    private static boolean hasLastPlayerPosition;
    private static boolean wasPlayerOnGround = true;
    private static boolean jumpCircleEnabled = true;
    private static boolean totemEffectEnabled = true;
    private static boolean cooldownVisualizerEnabled = true;
    private static boolean hitColorEnabled = true;
    private static boolean hitCounterEnabled = true;
    private static int lastTrackedTargetId = -1;
    private static int lastTrackedHurtTime;
    private static int hitCount;
    private static int comboCount;
    private static int maxComboCount;
    private static long lastHitAt;
    private static int lastTotemCount = -1;
    private static boolean fpsBoostEnabled;
    private static boolean fpsBoostNeedsApply;
    private static CloudStatus previousClouds;
    private static boolean previousEntityShadows;
    private static int previousRenderDistance;
    private static int previousSimulationDistance;
    private static boolean wasAttackDown;
    private static boolean wasUseDown;
    private static String selectedEmoteType = "dance";
    private static String selectedEmote = "Victory";
    private static boolean emotePlaying;
    private static final Deque<Long> attackClicks = new ArrayDeque<>();
    private static final Deque<Long> useClicks = new ArrayDeque<>();

    private static KeyMapping toggleHud;
    private static KeyMapping openMenu;
    private static KeyMapping toggleCrosshair;
    private static KeyMapping toggleStats;
    private static KeyMapping toggleVitals;
    private static KeyMapping toggleKeystrokes;
    private static KeyMapping toggleCoordinates;
    private static KeyMapping toggleDirection;
    private static KeyMapping toggleHunger;
    private static KeyMapping toggleSaturation;
    private static KeyMapping togglePing;
    private static KeyMapping toggleEffects;
    private static KeyMapping sprayAction;
    private static KeyMapping toggleArrayList;
    private static KeyMapping toggleFpsBoost;
    private static final Path CONFIG_FILE = FabricLoader.getInstance().getConfigDir().resolve("frozen_visuals.properties");

    @Override
    public void onInitializeClient() {
        loadConfig();
        KeyMapping.Category category = KeyMapping.Category.register(
                Identifier.fromNamespaceAndPath("frozen_visuals", "visuals")
        );

        openMenu = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.open_menu",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_RSHIFT,
                category
        ));
        toggleArrayList = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_arraylist",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_J,
                category
        ));
        toggleFpsBoost = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_fps_boost",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_H,
                category
        ));
        sprayAction = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.spray",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_V,
                category
        ));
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
        toggleStats = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_stats",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_F6,
                category
        ));
        toggleKeystrokes = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_keystrokes",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_F5,
                category
        ));
        toggleCoordinates = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_coordinates",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_F9,
                category
        ));
        toggleDirection = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_direction",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_F10,
                category
        ));
        toggleHunger = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_hunger",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_F11,
                category
        ));
        toggleSaturation = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_saturation",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_F12,
                category
        ));
        togglePing = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_ping",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_P,
                category
        ));
        toggleEffects = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_effects",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_O,
                category
        ));
        toggleVitals = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.frozen_visuals.toggle_vitals",
                InputConstants.Type.KEYSYM,
                InputConstants.KEY_F4,
                category
        ));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            if (client.player == null || client.level == null) {
                hasLastPlayerPosition = false;
            } else {
                cosmeticTick++;
                if (hitCounterEnabled && client.crosshairPickEntity instanceof net.minecraft.world.entity.LivingEntity hitTarget
                        && hitTarget.isAlive()) {
                    int targetId = hitTarget.getId();
                    int hurtTime = hitTarget.hurtTime;
                    if (targetId != lastTrackedTargetId) {
                        lastTrackedTargetId = targetId;
                        lastTrackedHurtTime = hurtTime;
                    } else {
                        if (hurtTime > lastTrackedHurtTime) {
                            long now = System.currentTimeMillis();
                            comboCount = now - lastHitAt <= 1800L ? comboCount + 1 : 1;
                            hitCount++;
                            if (comboCount > maxComboCount) {
                                maxComboCount = comboCount;
                                saveConfig();
                            }
                            lastHitAt = now;
                        }
                        lastTrackedHurtTime = hurtTime;
                    }
                } else {
                    lastTrackedTargetId = -1;
                    lastTrackedHurtTime = 0;
                }
                int currentTotems = client.player.getInventory().countItem(Items.TOTEM_OF_UNDYING);
                if (lastTotemCount >= 0 && totemEffectEnabled && currentTotems < lastTotemCount) spawnTotemEffect(client);
                lastTotemCount = currentTotems;
                boolean onGroundNow = client.player.onGround();
                if (jumpCircleEnabled && wasPlayerOnGround && !onGroundNow) spawnJumpCircle(client);
                wasPlayerOnGround = onGroundNow;
                if (sprayEnabled) {
                    while (sprayAction.consumeClick()) spawnSpray(client);
                } else {
                    while (sprayAction.consumeClick()) { /* consume disabled action */ }
                }
                double dx = client.player.getX() - lastPlayerX;
                double dz = client.player.getZ() - lastPlayerZ;
                if (iceTrailEnabled && cosmeticTick % 2 == 0 && hasLastPlayerPosition
                        && dx * dx + dz * dz > 0.0004) {
                    double distance = Math.sqrt(dx * dx + dz * dz);
                    double backX = -dx / distance;
                    double backZ = -dz / distance;
                    double sideX = -backZ * 0.16;
                    double sideZ = backX * 0.16;
                    double trailX = client.player.getX() + backX * 0.38;
                    double trailZ = client.player.getZ() + backZ * 0.38;
                    double trailY = client.player.getY() + 0.12;
                    client.level.addParticle(ParticleTypes.END_ROD, trailX + sideX, trailY, trailZ + sideZ, backX * 0.006, 0.018, backZ * 0.006);
                    client.level.addParticle(ParticleTypes.END_ROD, trailX - sideX, trailY + 0.08, trailZ - sideZ, backX * 0.006, 0.018, backZ * 0.006);
                    client.level.addParticle(ParticleTypes.SOUL_FIRE_FLAME, trailX, trailY + 0.16, trailZ, 0.0, 0.025, 0.0);
                    if (cosmeticTick % 4 == 0) {
                        client.level.addParticle(ParticleTypes.END_ROD, trailX, trailY + 0.25, trailZ, 0.0, 0.012, 0.0);
                    }
                }
                lastPlayerX = client.player.getX();
                lastPlayerY = client.player.getY();
                lastPlayerZ = client.player.getZ();
                hasLastPlayerPosition = true;
            }
            if (fpsBoostNeedsApply && client.player != null) {
                fpsBoostNeedsApply = false;
                setFpsBoostEnabled(true);
            }
            while (openMenu.consumeClick()) {
                if (client.screen == null) client.setScreen(new FrozenVisualsScreen());
            }
            boolean changed = false;
            while (toggleArrayList.consumeClick()) { arrayListEnabled = !arrayListEnabled; changed = true; }
            while (toggleFpsBoost.consumeClick()) setFpsBoostEnabled(!fpsBoostEnabled);
            while (toggleHud.consumeClick()) { hudEnabled = !hudEnabled; changed = true; }
            while (toggleCrosshair.consumeClick()) { crosshairEnabled = !crosshairEnabled; changed = true; }
            while (toggleStats.consumeClick()) { cpsEnabled = !cpsEnabled; changed = true; }
            while (toggleVitals.consumeClick()) { vitalsEnabled = !vitalsEnabled; changed = true; }
            while (toggleKeystrokes.consumeClick()) { keystrokesEnabled = !keystrokesEnabled; changed = true; }
            while (toggleCoordinates.consumeClick()) { coordinatesEnabled = !coordinatesEnabled; changed = true; }
            while (toggleDirection.consumeClick()) { directionEnabled = !directionEnabled; changed = true; }
            while (toggleHunger.consumeClick()) { hungerEnabled = !hungerEnabled; changed = true; }
            while (toggleSaturation.consumeClick()) { saturationEnabled = !saturationEnabled; changed = true; }
            while (togglePing.consumeClick()) { pingEnabled = !pingEnabled; changed = true; }
            while (toggleEffects.consumeClick()) { effectsEnabled = !effectsEnabled; changed = true; }
            if (changed) saveConfig();

            long now = System.currentTimeMillis();
            boolean attackDown = client.player != null && client.options.keyAttack.isDown();
            boolean useDown = client.player != null && client.options.keyUse.isDown();
            if (attackDown && !wasAttackDown) {
                attackClicks.addLast(now);
                if (swordTrailEnabled && client.player != null && client.level != null) spawnSwordTrail(client);
            }
            if (useDown && !wasUseDown) useClicks.addLast(now);
            wasAttackDown = attackDown;
            wasUseDown = useDown;
            pruneClicks(attackClicks, now);
            pruneClicks(useClicks, now);
        });

        HudElementRegistry.attachElementBefore(
                VanillaHudElements.CHAT,
                Identifier.fromNamespaceAndPath("frozen_visuals", "keystrokes"),
                FrozenVisuals::renderHud
        );
        HudElementRegistry.replaceElement(
                VanillaHudElements.CROSSHAIR,
                ignored -> FrozenVisuals::renderCrosshair
        );
    }

    static void selectEmote(String type, String name) {
        if (!"dance".equals(type) && !"spray".equals(type)) return;
        selectedEmoteType = type;
        selectedEmote = name;
        emotePlaying = "dance".equals(type);
        Minecraft client = Minecraft.getInstance();
        if ("spray".equals(type) && client.player != null && client.level != null) {
            spawnSpray(client);
        }
    }

    static void stopEmote() {
        emotePlaying = false;
    }

    static String getSelectedEmoteType() { return selectedEmoteType; }
    static String getSelectedEmote() { return selectedEmote; }
    static boolean isEmotePlaying() { return emotePlaying; }

    static boolean getOption(String option) {
        return switch (option) {
            case "hud" -> hudEnabled;
            case "target_hud" -> targetHudEnabled;
            case "crosshair" -> crosshairEnabled;
            case "cps" -> cpsEnabled;
            case "vitals" -> vitalsEnabled;
            case "armor_hud" -> armorHudEnabled;
            case "keystrokes" -> keystrokesEnabled;
            case "coordinates" -> coordinatesEnabled;
            case "direction" -> directionEnabled;
            case "hunger" -> hungerEnabled;
            case "saturation" -> saturationEnabled;
            case "ping" -> pingEnabled;
            case "effects" -> effectsEnabled;
            case "fps_boost" -> fpsBoostEnabled;
            case "ice_trail" -> iceTrailEnabled;
            case "sword_trail" -> swordTrailEnabled;
            case "spray" -> sprayEnabled;
            case "jump_circle" -> jumpCircleEnabled;
            case "totem_effect" -> totemEffectEnabled;
            case "cooldown_visualizer" -> cooldownVisualizerEnabled;
            case "hit_color" -> hitColorEnabled;
            case "hit_counter" -> hitCounterEnabled;
            case "arraylist" -> arrayListEnabled;
            default -> false;
        };
    }

    static void setOption(String option, boolean value) {
        switch (option) {
            case "hud" -> hudEnabled = value;
            case "target_hud" -> targetHudEnabled = value;
            case "crosshair" -> crosshairEnabled = value;
            case "cps" -> cpsEnabled = value;
            case "vitals" -> vitalsEnabled = value;
            case "armor_hud" -> armorHudEnabled = value;
            case "keystrokes" -> keystrokesEnabled = value;
            case "coordinates" -> coordinatesEnabled = value;
            case "direction" -> directionEnabled = value;
            case "hunger" -> hungerEnabled = value;
            case "saturation" -> saturationEnabled = value;
            case "ping" -> pingEnabled = value;
            case "effects" -> effectsEnabled = value;
            case "fps_boost" -> { setFpsBoostEnabled(value); return; }
            case "ice_trail" -> iceTrailEnabled = value;
            case "sword_trail" -> swordTrailEnabled = value;
            case "spray" -> sprayEnabled = value;
            case "jump_circle" -> jumpCircleEnabled = value;
            case "totem_effect" -> totemEffectEnabled = value;
            case "cooldown_visualizer" -> cooldownVisualizerEnabled = value;
            case "hit_color" -> hitColorEnabled = value;
            case "hit_counter" -> { hitCounterEnabled = value; if (!value) { hitCount = 0; comboCount = 0; } }
            case "arraylist" -> arrayListEnabled = value;
            default -> { return; }
        }
        saveConfig();
    }

    static String getActiveTheme() {
        return activeTheme;
    }

    static int getHudScaleLevel() {
        return hudScaleLevel;
    }

    static int[] getEditorPositions() { return new int[]{hudX, hudY, arrayListX, arrayListY}; }

    static void setEditorPositions(int x, int y, int listX, int listY) {
        hudX = Math.max(0, x); hudY = Math.max(0, y);
        arrayListX = Math.max(0, listX); arrayListY = Math.max(0, listY);
        saveConfig();
    }

    static void setHudScaleLevel(int level) {
        hudScaleLevel = Math.max(0, Math.min(2, level));
        saveConfig();
    }

    static void applyTheme(String theme) {
        switch (theme) {
            case "ice" -> {
                activeTheme = "ice";
                ICE = 0xFF79DFFF;
                PANEL = 0xB8102238;
            }
            case "clean" -> {
                activeTheme = "clean";
                ICE = 0xFFEAF2FF;
                PANEL = 0xB81B2430;
            }
            case "nature" -> {
                activeTheme = "nature";
                ICE = 0xFF9BE28F;
                PANEL = 0xB81B3328;
            }
            default -> { return; }
        }
        saveConfig();
    }

    static void applyPreset(String preset) {
        switch (preset) {
            case "pvp" -> {
                setOption("hud", true);
                setOption("crosshair", true);
                setOption("cps", true);
                setOption("vitals", true);
                setOption("armor_hud", true);
                setOption("keystrokes", true);
                setOption("coordinates", false);
                setOption("direction", false);
                setOption("hunger", false);
                setOption("saturation", false);
                setOption("ping", true);
                setOption("effects", true);
                setOption("arraylist", true);
            }
            case "minimal" -> {
                setOption("hud", true);
                setOption("crosshair", true);
                setOption("cps", false);
                setOption("vitals", false);
                setOption("keystrokes", false);
                setOption("coordinates", false);
                setOption("direction", false);
                setOption("hunger", false);
                setOption("saturation", false);
                setOption("ping", false);
                setOption("effects", false);
                setOption("arraylist", false);
            }
            case "performance" -> {
                setOption("fps_boost", true);
                setOption("hud", false);
                setOption("crosshair", true);
                setOption("cps", false);
                setOption("vitals", false);
                setOption("keystrokes", false);
                setOption("arraylist", false);
            }
            default -> { return; }
        }
        saveConfig();
    }

    static void setFpsBoostEnabled(boolean enabled) {
        if (fpsBoostEnabled == enabled) return;
        Minecraft client = Minecraft.getInstance();
        if (enabled) {
            previousClouds = client.options.cloudStatus().get();
            previousEntityShadows = client.options.entityShadows().get();
            previousRenderDistance = client.options.renderDistance().get();
            previousSimulationDistance = client.options.simulationDistance().get();
            client.options.cloudStatus().set(CloudStatus.OFF);
            client.options.entityShadows().set(false);
            client.options.renderDistance().set(Math.min(previousRenderDistance, 4));
            client.options.simulationDistance().set(Math.min(previousSimulationDistance, 2));
        } else {
            if (previousClouds != null) client.options.cloudStatus().set(previousClouds);
            client.options.entityShadows().set(previousEntityShadows);
            if (previousRenderDistance > 0) client.options.renderDistance().set(previousRenderDistance);
            if (previousSimulationDistance > 0) client.options.simulationDistance().set(previousSimulationDistance);
        }
        fpsBoostEnabled = enabled;
        client.options.save();
        saveConfig();
    }

    private static void loadConfig() {
        if (!Files.exists(CONFIG_FILE)) return;
        Properties properties = new Properties();
        try (var reader = Files.newBufferedReader(CONFIG_FILE)) {
            properties.load(reader);
            hudEnabled = Boolean.parseBoolean(properties.getProperty("hud", "true"));
            targetHudEnabled = Boolean.parseBoolean(properties.getProperty("target_hud", "true"));
            crosshairEnabled = Boolean.parseBoolean(properties.getProperty("crosshair", "true"));
            boolean legacyStats = Boolean.parseBoolean(properties.getProperty("stats", "true"));
            cpsEnabled = Boolean.parseBoolean(properties.getProperty("cps", Boolean.toString(legacyStats)));
            vitalsEnabled = Boolean.parseBoolean(properties.getProperty("vitals", Boolean.toString(legacyStats)));
            armorHudEnabled = Boolean.parseBoolean(properties.getProperty("armor_hud", "true"));
            keystrokesEnabled = Boolean.parseBoolean(properties.getProperty("keystrokes", "true"));
            coordinatesEnabled = Boolean.parseBoolean(properties.getProperty("coordinates", "true"));
            directionEnabled = Boolean.parseBoolean(properties.getProperty("direction", "true"));
            hungerEnabled = Boolean.parseBoolean(properties.getProperty("hunger", "true"));
            saturationEnabled = Boolean.parseBoolean(properties.getProperty("saturation", "true"));
            pingEnabled = Boolean.parseBoolean(properties.getProperty("ping", "true"));
            effectsEnabled = Boolean.parseBoolean(properties.getProperty("effects", "true"));
            iceTrailEnabled = Boolean.parseBoolean(properties.getProperty("ice_trail", "true"));
            swordTrailEnabled = Boolean.parseBoolean(properties.getProperty("sword_trail", "true"));
            sprayEnabled = Boolean.parseBoolean(properties.getProperty("spray", "true"));
            jumpCircleEnabled = Boolean.parseBoolean(properties.getProperty("jump_circle", "true"));
            totemEffectEnabled = Boolean.parseBoolean(properties.getProperty("totem_effect", "true"));
            cooldownVisualizerEnabled = Boolean.parseBoolean(properties.getProperty("cooldown_visualizer", "true"));
            hitColorEnabled = Boolean.parseBoolean(properties.getProperty("hit_color", "true"));
            hitCounterEnabled = Boolean.parseBoolean(properties.getProperty("hit_counter", "true"));
            maxComboCount = Math.max(0, Integer.parseInt(properties.getProperty("max_combo", "0")));
            arrayListEnabled = Boolean.parseBoolean(properties.getProperty("arraylist", "true"));
            applyThemeWithoutSaving(properties.getProperty("theme", "ice"));
            hudScaleLevel = Math.max(0, Math.min(2, Integer.parseInt(properties.getProperty("hud_scale", "1"))));
            hudX = Math.max(0, Integer.parseInt(properties.getProperty("hud_x", "8")));
            hudY = Math.max(0, Integer.parseInt(properties.getProperty("hud_y", "8")));
            arrayListX = Math.max(0, Integer.parseInt(properties.getProperty("arraylist_x", "0")));
            arrayListY = Math.max(0, Integer.parseInt(properties.getProperty("arraylist_y", "8")));
            boolean savedFpsBoost = Boolean.parseBoolean(properties.getProperty("fps_boost", "false"));
            fpsBoostEnabled = false;
            fpsBoostNeedsApply = savedFpsBoost;
        } catch (IOException exception) {
            System.err.println("[Frozen Visuals] Could not read config: " + exception.getMessage());
        }
    }

    private static void applyThemeWithoutSaving(String theme) {
        switch (theme) {
            case "clean" -> {
                activeTheme = "clean";
                ICE = 0xFFEAF2FF;
                PANEL = 0xB81B2430;
            }
            case "nature" -> {
                activeTheme = "nature";
                ICE = 0xFF9BE28F;
                PANEL = 0xB81B3328;
            }
            default -> {
                activeTheme = "ice";
                ICE = 0xFF79DFFF;
                PANEL = 0xB8102238;
            }
        }
    }

    private static void saveConfig() {
        Properties properties = new Properties();
        properties.setProperty("hud", Boolean.toString(hudEnabled));
        properties.setProperty("target_hud", Boolean.toString(targetHudEnabled));
        properties.setProperty("crosshair", Boolean.toString(crosshairEnabled));
        properties.setProperty("cps", Boolean.toString(cpsEnabled));
        properties.setProperty("vitals", Boolean.toString(vitalsEnabled));
        properties.setProperty("armor_hud", Boolean.toString(armorHudEnabled));
        properties.setProperty("keystrokes", Boolean.toString(keystrokesEnabled));
        properties.setProperty("coordinates", Boolean.toString(coordinatesEnabled));
        properties.setProperty("direction", Boolean.toString(directionEnabled));
        properties.setProperty("hunger", Boolean.toString(hungerEnabled));
        properties.setProperty("saturation", Boolean.toString(saturationEnabled));
        properties.setProperty("ping", Boolean.toString(pingEnabled));
        properties.setProperty("effects", Boolean.toString(effectsEnabled));
        properties.setProperty("ice_trail", Boolean.toString(iceTrailEnabled));
        properties.setProperty("sword_trail", Boolean.toString(swordTrailEnabled));
        properties.setProperty("spray", Boolean.toString(sprayEnabled));
        properties.setProperty("jump_circle", Boolean.toString(jumpCircleEnabled));
        properties.setProperty("totem_effect", Boolean.toString(totemEffectEnabled));
        properties.setProperty("cooldown_visualizer", Boolean.toString(cooldownVisualizerEnabled));
        properties.setProperty("hit_color", Boolean.toString(hitColorEnabled));
        properties.setProperty("hit_counter", Boolean.toString(hitCounterEnabled));
        properties.setProperty("max_combo", Integer.toString(maxComboCount));
        properties.setProperty("arraylist", Boolean.toString(arrayListEnabled));
        properties.setProperty("theme", activeTheme);
        properties.setProperty("hud_scale", Integer.toString(hudScaleLevel));
        properties.setProperty("hud_x", Integer.toString(hudX));
        properties.setProperty("hud_y", Integer.toString(hudY));
        properties.setProperty("arraylist_x", Integer.toString(arrayListX));
        properties.setProperty("arraylist_y", Integer.toString(arrayListY));
        properties.setProperty("fps_boost", Boolean.toString(fpsBoostEnabled));
        try {
            Files.createDirectories(CONFIG_FILE.getParent());
            try (var writer = Files.newBufferedWriter(CONFIG_FILE)) {
                properties.store(writer, "Frozen Visuals settings");
            }
        } catch (IOException exception) {
            System.err.println("[Frozen Visuals] Could not save config: " + exception.getMessage());
        }
    }


    private static void spawnTotemEffect(Minecraft client) {
        if (client.player == null || client.level == null) return;
        double cx = client.player.getX();
        double cy = client.player.getY() + 1.0;
        double cz = client.player.getZ();
        // Compact client-side golden/ice burst when a totem is consumed.
        for (int i = 0; i < 36; i++) {
            double angle = Math.PI * 2.0 * i / 36.0;
            double speed = 0.045 + (i % 3) * 0.012;
            double vx = Math.cos(angle) * speed;
            double vz = Math.sin(angle) * speed;
            client.level.addParticle(ParticleTypes.TOTEM_OF_UNDYING, cx, cy, cz, vx, 0.035 + (i % 4) * 0.012, vz);
            if (i % 3 == 0) client.level.addParticle(ParticleTypes.END_ROD,
                    cx + Math.cos(angle) * 0.35, cy + 0.25, cz + Math.sin(angle) * 0.35,
                    vx * 0.35, 0.025, vz * 0.35);
        }
        for (int i = 0; i < 12; i++) {
            double angle = Math.PI * 2.0 * i / 12.0;
            client.level.addParticle(ParticleTypes.HAPPY_VILLAGER,
                    cx + Math.cos(angle) * 0.55, cy + 0.15, cz + Math.sin(angle) * 0.55,
                    0.0, 0.035, 0.0);
        }
    }

    private static void spawnJumpCircle(Minecraft client) {
        if (client.player == null || client.level == null) return;
        double cx = client.player.getX();
        double cy = client.player.getY() + 0.04;
        double cz = client.player.getZ();
        for (int i = 0; i < 28; i++) {
            double angle = Math.PI * 2.0 * i / 28.0;
            double radius = 0.22 + (i % 2) * 0.025;
            double px = cx + Math.cos(angle) * radius;
            double pz = cz + Math.sin(angle) * radius;
            client.level.addParticle(ParticleTypes.END_ROD, px, cy, pz,
                    Math.cos(angle) * 0.012, 0.018, Math.sin(angle) * 0.012);
            if (i % 2 == 0) client.level.addParticle(ParticleTypes.SNOWFLAKE, px, cy + 0.015, pz, 0.0, 0.025, 0.0);
        }
    }

    private static void spawnSwordTrail(Minecraft client) {
        if (client.player == null || client.level == null) return;
        var look = client.player.getLookAngle();
        double baseX = client.player.getX() + look.x * 0.72;
        double baseY = client.player.getY() + 1.05 + look.y * 0.35;
        double baseZ = client.player.getZ() + look.z * 0.72;
        double sideX = -look.z;
        double sideZ = look.x;
        for (int i = 0; i < 7; i++) {
            double angle = -1.15 + (2.30 * i / 6.0);
            double offset = Math.sin(angle) * 0.42;
            double lift = Math.cos(angle) * 0.12;
            double px = baseX + sideX * offset;
            double py = baseY + lift + Math.abs(offset) * 0.12;
            double pz = baseZ + sideZ * offset;
            client.level.addParticle(ParticleTypes.END_ROD, px, py, pz,
                    sideX * 0.008, 0.012, sideZ * 0.008);
            if (i % 2 == 0) client.level.addParticle(ParticleTypes.SOUL_FIRE_FLAME,
                    px, py + 0.035, pz, sideX * 0.004, 0.018, sideZ * 0.004);
        }
    }

    private static void spawnSpray(Minecraft client) {
        if (client.player == null || client.level == null) return;
        double centerX = client.player.getX();
        double centerY = client.player.getY() + 1.0;
        double centerZ = client.player.getZ();
        // Each free spray has its own particle style. These are client-side effects.
        var particle = switch (selectedEmote) {
            case "Crown" -> ParticleTypes.HAPPY_VILLAGER;
            case "Skull" -> ParticleTypes.CRIT;
            case "GG" -> ParticleTypes.HEART;
            default -> ParticleTypes.SNOWFLAKE;
        };
        int count = "Crown".equals(selectedEmote) ? 14 : 18;
        for (int i = 0; i < count; i++) {
            double angle = Math.PI * 2.0 * i / count;
            double speed = 0.035 + Math.random() * 0.045;
            double vx = Math.cos(angle) * speed;
            double vz = Math.sin(angle) * speed;
            double vy = 0.015 + Math.random() * 0.045;
            client.level.addParticle(particle, centerX, centerY, centerZ, vx, vy, vz);
        }
    }

    private static void pruneClicks(Deque<Long> clicks, long now) {
        while (!clicks.isEmpty() && now - clicks.peekFirst() >= CPS_WINDOW_MS) {
            clicks.removeFirst();
        }
    }

    private static void renderHud(GuiGraphics graphics, net.minecraft.client.DeltaTracker tickCounter) {
        Minecraft client = Minecraft.getInstance();
        if (client.player == null || client.options.hideGui) return;
        renderTargetHud(graphics, client);
        if (!hudEnabled) return;

        graphics.pose().pushMatrix();
        float scale = HUD_SCALES[hudScaleLevel];
        graphics.pose().scale(scale, scale);
        int x = hudX;
        int y = hudY;
        int screenWidth = Math.max(1, (int) (client.getWindow().getGuiScaledWidth() / scale));
        int panelWidth = Math.min(174, Math.max(150, screenWidth - x - 8));
        int rowHeight = 15;
        int rows = (cpsEnabled ? 1 : 0) + (vitalsEnabled ? 1 : 0)
                + (armorHudEnabled ? 1 : 0) + (coordinatesEnabled ? 1 : 0)
                + (directionEnabled ? 1 : 0) + (hungerEnabled ? 1 : 0)
                + (saturationEnabled ? 1 : 0) + (pingEnabled ? 1 : 0)
                + (effectsEnabled ? 1 : 0) + (cooldownVisualizerEnabled ? 1 : 0);
        int panelHeight = 30 + (keystrokesEnabled ? 39 : 0) + rows * rowHeight + (rows > 0 ? 7 : 0);

        // Frosted-glass card with a crisp ice edge and a compact title bar.
        graphics.fill(x - 1, y - 1, x + panelWidth + 1, y + panelHeight + 1, 0xDD63DFFF);
        graphics.fill(x, y, x + panelWidth, y + panelHeight, 0xE8071425);
        graphics.fill(x, y, x + panelWidth, y + 3, 0xFF79DFFF);
        graphics.fill(x, y + 3, x + 2, y + panelHeight, 0xFF277EA8);
        graphics.fill(x + 7, y + 8, x + 9, y + 20, 0xFF79DFFF);
        graphics.fill(x + 12, y + 7, x + 70, y + 21, 0x663D83A5);
        graphics.drawString(client.font, "FROZEN", x + 16, y + 8, 0xFFEAF9FF, true);
        String fpsText = client.getFps() + " FPS";
        int fpsWidth = client.font.width(fpsText);
        graphics.fill(x + panelWidth - fpsWidth - 15, y + 6, x + panelWidth - 6, y + 21, 0xAA15506B);
        graphics.drawString(client.font, fpsText, x + panelWidth - fpsWidth - 10, y + 9, 0xFF8BE5FF, true);
        graphics.fill(x + 7, y + 25, x + panelWidth - 7, y + 26, 0x663D83A5);
        graphics.drawString(client.font, "PVP  •  1.21.11", x + 9, y + 30,
                0xFF75CFF4, false);

        int cursorY = y + 43;
        if (keystrokesEnabled) {
            int center = x + panelWidth / 2;
            drawKey(graphics, client, "W", center - 10, cursorY, client.options.keyUp.isDown());
            drawKey(graphics, client, "A", center - 33, cursorY + 12, client.options.keyLeft.isDown());
            drawKey(graphics, client, "S", center - 10, cursorY + 12, client.options.keyDown.isDown());
            drawKey(graphics, client, "D", center + 13, cursorY + 12, client.options.keyRight.isDown());
            cursorY += 38;
            if (rows > 0) graphics.fill(x + 7, cursorY - 1, x + panelWidth - 7, cursorY, 0x553D83A5);
        }

        if (cpsEnabled) {
            drawHudRow(graphics, client, x, cursorY, panelWidth, "CPS", "L " + attackClicks.size() + "  R " + useClicks.size(), ICE);
            cursorY += rowHeight;
        }
        if (vitalsEnabled) {
            drawHudRow(graphics, client, x, cursorY, panelWidth, "HEALTH",
                    String.format(java.util.Locale.ROOT, "%.1f / %.1f HP", client.player.getHealth(), client.player.getMaxHealth()),
                    0xFFFFD5E1);
            cursorY += rowHeight;
        }
        if (armorHudEnabled) {
            int armor = client.player.getArmorValue();
            drawHudRow(graphics, client, x, cursorY, panelWidth, "ARMOR",
                    armor + " / 20", armor >= 15 ? 0xFF8BE5FF : 0xFFFFC978);
            cursorY += rowHeight;
        }
        if (coordinatesEnabled) {
            String coords = String.format(java.util.Locale.ROOT, "%.0f  %.0f  %.0f",
                    client.player.getX(), client.player.getY(), client.player.getZ());
            drawHudRow(graphics, client, x, cursorY, panelWidth, "XYZ", coords, 0xFFEAF9FF);
            cursorY += rowHeight;
        }
        if (directionEnabled) {
            drawHudRow(graphics, client, x, cursorY, panelWidth, "FACING",
                    client.player.getDirection().getName().toUpperCase(java.util.Locale.ROOT), ICE);
            cursorY += rowHeight;
        }
        if (hungerEnabled) {
            drawHudRow(graphics, client, x, cursorY, panelWidth, "FOOD",
                    Integer.toString(client.player.getFoodData().getFoodLevel()), 0xFFFFD58A);
            cursorY += rowHeight;
        }
        if (saturationEnabled) {
            drawHudRow(graphics, client, x, cursorY, panelWidth, "SAT",
                    String.format(java.util.Locale.ROOT, "%.1f", client.player.getFoodData().getSaturationLevel()), ICE);
            cursorY += rowHeight;
        }
        if (pingEnabled) {
            var connection = client.getConnection();
            var info = connection == null ? null : connection.getPlayerInfo(client.player.getUUID());
            drawHudRow(graphics, client, x, cursorY, panelWidth, "PING",
                    info == null ? "--" : info.getLatency() + " ms", 0xFF9BE8FF);
            cursorY += rowHeight;
        }
        if (cooldownVisualizerEnabled) {
            float cooldown = client.player.getAttackStrengthScale(0.0F);
            int barX = x + 8;
            int barY = cursorY;
            int barWidth = panelWidth - 16;
            graphics.drawString(client.font, "COOLDOWN", barX + 2, barY + 2, 0xFFBCEEFF, false);
            graphics.fill(barX, barY + 13, barX + barWidth, barY + 17, 0xFF243C50);
            graphics.fill(barX, barY + 13, barX + Math.round(barWidth * cooldown), barY + 17, 0xFF79DFFF);
            cursorY += rowHeight;
        }
        if (effectsEnabled) {
            drawHudRow(graphics, client, x, cursorY, panelWidth, "EFFECTS",
                    Integer.toString(client.player.getActiveEffects().size()), 0xFFC5F4D1);
        }

        if (arrayListEnabled) {
            java.util.List<String> modules = new java.util.ArrayList<>();
            if (hudEnabled) modules.add("HUD");
            if (targetHudEnabled) modules.add("TARGET HUD");
            if (crosshairEnabled) modules.add("CROSSHAIR");
            if (cpsEnabled) modules.add("CPS");
            if (vitalsEnabled) modules.add("VITALS");
            if (armorHudEnabled) modules.add("ARMOR HUD");
            if (keystrokesEnabled) modules.add("KEYSTROKES");
            if (coordinatesEnabled) modules.add("COORDINATES");
            if (directionEnabled) modules.add("DIRECTION");
            if (hungerEnabled) modules.add("FOOD");
            if (saturationEnabled) modules.add("SATURATION");
            if (pingEnabled) modules.add("PING");
            if (effectsEnabled) modules.add("EFFECTS");
            if (iceTrailEnabled) modules.add("PLAYER TRAIL");
            if (swordTrailEnabled) modules.add("SWORD TRAIL");
            if (sprayEnabled) modules.add("SNOW SPRAY");
            if (fpsBoostEnabled) modules.add("FPS BOOST");
            int listX = arrayListX == 0 ? Math.max(8, screenWidth - 142) : arrayListX;
            int listY = arrayListY;
            for (String module : modules) {
                int textWidth = client.font.width(module);
                int left = Math.max(0, Math.min(listX, screenWidth - textWidth - 17));
                int right = left + textWidth + 13;
                graphics.fill(left, listY, right, listY + 14, 0xC90A1A2B);
                graphics.fill(right - 2, listY, right, listY + 14, ICE);
                graphics.fill(left, listY, left + 2, listY + 14, 0xFF277EA8);
                graphics.drawString(client.font, module, left + 6, listY + 3, 0xFFEAF9FF, false);
                listY += 16;
            }
        }
        graphics.pose().popMatrix();
    }

    private static void renderTargetHud(GuiGraphics graphics, Minecraft client) {
        if (!targetHudEnabled || !(client.crosshairPickEntity instanceof net.minecraft.world.entity.LivingEntity target)
                || !target.isAlive()) return;

        int screenWidth = client.getWindow().getGuiScaledWidth();
        int x = (screenWidth - 166) / 2;
        int y = 42;
        int healthColor = hitColorEnabled && target.hurtTime > 0 ? 0xFFFF626F : 0xFF65D8FF;
        float maxHealth = Math.max(1.0F, target.getMaxHealth());
        float health = Math.max(0.0F, Math.min(maxHealth, target.getHealth()));
        int barWidth = Math.round(146.0F * health / maxHealth);

        graphics.fill(x - 1, y - 1, x + 167, y + 49, 0xDD43CFFF);
        graphics.fill(x, y, x + 166, y + 48, 0xEA071426);
        graphics.fill(x, y, x + 166, y + 3, 0xFF83E6FF);
        graphics.fill(x + 5, y + 6, x + 7, y + 20, 0xFF79DFFF);
        graphics.drawString(client.font, "TARGET", x + 11, y + 6, 0xFF75CFF4, false);
        graphics.drawString(client.font, target.getDisplayName(), x + 11, y + 17, 0xFFEAF9FF, true);
        String healthText = String.format(java.util.Locale.ROOT, "%.1f / %.1f HP", health, maxHealth);
        int textWidth = client.font.width(healthText);
        graphics.drawString(client.font, healthText, x + 157 - textWidth, y + 8, 0xFFBCEEFF, false);
        graphics.fill(x + 9, y + 34, x + 157, y + 39, 0xFF243C50);
        if (barWidth > 0) graphics.fill(x + 9, y + 34, x + 9 + barWidth, y + 39, healthColor);
        graphics.fill(x + 9, y + 41, x + 157, y + 42, 0x553D83A5);
        if (hitCounterEnabled) {
            long elapsed = System.currentTimeMillis() - lastHitAt;
            if (elapsed > 1800L) comboCount = 0;
            String hits = "HITS " + hitCount + "   COMBO x" + comboCount + "   BEST x" + maxComboCount;
            int hitsWidth = client.font.width(hits);
            graphics.drawString(client.font, hits, x + (166 - hitsWidth) / 2, y + 43, 0xFF8BE5FF, true);
        }
    }

    private static void drawKey(GuiGraphics graphics, Minecraft client, String key, int x, int y, boolean pressed) {
        int fill = pressed ? 0xFF176B91 : 0xCC10283D;
        int edge = pressed ? 0xFF8BE5FF : 0xFF397B9A;
        graphics.fill(x, y, x + 20, y + 11, edge);
        graphics.fill(x + 1, y + 1, x + 19, y + 10, fill);
        int textWidth = client.font.width(key);
        graphics.drawString(client.font, key, x + (20 - textWidth) / 2, y + 2,
                pressed ? 0xFFFFFFFF : 0xFFBCEEFF, true);
    }

    private static void drawHudRow(GuiGraphics graphics, Minecraft client, int x, int y,
                                   int width, String label, String value, int valueColor) {
        graphics.fill(x + 6, y, x + width - 6, y + 13, 0x552A526A);
        graphics.drawString(client.font, label, x + 10, y + 3, 0xFF9BBBD0, false);
        int valueWidth = client.font.width(value);
        graphics.drawString(client.font, value, x + width - valueWidth - 10, y + 3, valueColor, true);
    }

    private static void renderCrosshair(GuiGraphics graphics, net.minecraft.client.DeltaTracker tickCounter) {
        Minecraft client = Minecraft.getInstance();
        if (!crosshairEnabled || client.player == null || client.options.hideGui
                || !client.options.getCameraType().isFirstPerson()) return;

        int cx = client.getWindow().getGuiScaledWidth() / 2;
        int cy = client.getWindow().getGuiScaledHeight() / 2;
        graphics.fill(cx - 1, cy - 5, cx + 1, cy - 2, ICE);
        graphics.fill(cx - 1, cy + 2, cx + 1, cy + 5, ICE);
        graphics.fill(cx - 5, cy - 1, cx - 2, cy + 1, ICE);
        graphics.fill(cx + 2, cy - 1, cx + 5, cy + 1, ICE);
        graphics.fill(cx - 1, cy - 1, cx + 1, cy + 1, 0xFFFFFFFF);
    }
}
