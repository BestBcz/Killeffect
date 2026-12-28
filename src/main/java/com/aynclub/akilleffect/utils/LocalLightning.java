package com.aynclub.akilleffect.utils;

import com.github.retrooper.packetevents.PacketEvents;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerSpawnWeatherEntity;
import io.github.retrooper.packetevents.util.SpigotReflectionUtil;
import org.bukkit.Location;
import org.bukkit.Sound;
import org.bukkit.entity.Player;

import java.util.List;
import java.util.concurrent.ThreadLocalRandom;

public final class LocalLightning {
    private LocalLightning() {
    }

    public static void play(Location location, List<Player> players) {
        if (players.isEmpty()) {
            return;
        }
        int entityId = SpigotReflectionUtil.generateEntityId(location.getWorld());
        float thunderPitch = 0.8F + ThreadLocalRandom.current().nextFloat() * 0.2F;
        float explodePitch = 0.5F + ThreadLocalRandom.current().nextFloat() * 0.2F;
        for (Player player : players) {
            try {
                player.playSound(location, Sound.AMBIENCE_THUNDER, 10000F, thunderPitch);
                player.playSound(location, Sound.EXPLODE, 2.0F, explodePitch);
                PacketEvents.getAPI().getPlayerManager().sendPacket(player,
                        new WrapperPlayServerSpawnWeatherEntity(entityId, (byte) 1,
                                location.getX(), location.getY(), location.getZ()));
            } catch (RuntimeException ignored) {
                // A disconnected client must not interrupt the kill flow or other recipients.
            }
        }
    }
}
