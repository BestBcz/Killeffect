package com.aynclub.akilleffect.effect.special;

import com.aynclub.akilleffect.effect.LocalEffect;
import com.aynclub.akilleffect.utils.ItemsUtils;
import com.aynclub.akilleffect.utils.inventory.Heads;
import com.github.retrooper.packetevents.protocol.entity.type.EntityTypes;
import com.github.retrooper.packetevents.util.Vector3d;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerEntityVelocity;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerSpawnEntity;
import org.bukkit.entity.Player;

import java.util.Optional;
import java.util.UUID;

public final class Meteorite extends LocalEffect {
    private static final int FLIGHT_TICKS = 16;
    private static final double DRAG = 0.95;
    private static final Vector3d TRAVEL = new Vector3d(0, -11, 9);

    public Meteorite() {
        super("meteorite", "&6陨石", ItemsUtils.getSkull(Heads.Fire.getTexture()),
                "&7一颗火球斜落到击杀点，", "&7只播放爆炸效果，不造成伤害。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        // Preserve the old offset, but aim at the actual death position. A real fireball
        // with the dead player as shooter can be discarded by the very first server tick.
        int id = scene.entityId();
        UUID uuid = UUID.randomUUID();
        Vector3d start = position(scene.at(0, 11, -9));
        Vector3d direction = TRAVEL.normalize();
        // 1.8 uses the spawn vector for acceleration, not initial motion.
        // Solve v[n+1] = (v[n] + 0.1) * 0.95 for the speed covering TRAVEL in 16 ticks.
        double terminal = 0.1 * DRAG / (1 - DRAG);
        double series = (1 - Math.pow(DRAG, FLIGHT_TICKS)) / (1 - DRAG);
        Vector3d velocity = direction.multiply(terminal + (TRAVEL.length() - terminal * FLIGHT_TICKS) / series);
        scene.broadcast(p -> {
            send(p, new WrapperPlayServerSpawnEntity(id, Optional.of(uuid), EntityTypes.FIREBALL,
                    start, 0, 0, 0, id, Optional.of(direction.multiply(0.1))));
            send(p, new WrapperPlayServerEntityVelocity(id, velocity));
        });
        scene.animate(FLIGHT_TICKS, tick -> {
            if (tick == FLIGHT_TICKS) scene.explode(scene.at(0, 0, 0));
        });
    }
}
