package com.aynclub.akilleffect.effect.special;

import com.aynclub.akilleffect.effect.LocalEffect;
import com.aynclub.akilleffect.utils.ItemsUtils;
import com.aynclub.akilleffect.utils.inventory.Heads;
import com.github.retrooper.packetevents.protocol.entity.type.EntityTypes;
import com.github.retrooper.packetevents.util.Vector3d;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerEntityTeleport;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerSpawnLivingEntity;
import org.bukkit.Effect;
import org.bukkit.entity.Player;

import java.util.List;
import java.util.UUID;

public final class Squid extends LocalEffect {
    // f14bffb put the stand at -1.3. A passenger sat at 75% of the 1.975-block stand height.
    private static final double SEAT = 1.975 * 0.75;
    private static final double BASE = -1.3;
    private static final int DURATION = 20;

    public Squid() {
        super("squid", "&3鱿鱼升空", ItemsUtils.getSkull(Heads.SQUID.getTexture()),
                "&7鱿鱼拖着火焰飞向空中，", "&7一秒后在高处爆开。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        int id = scene.entityId();
        UUID uuid = UUID.randomUUID();
        Vector3d start = position(scene.at(0, BASE + SEAT, 0));
        // Send the passenger position directly. No server mob spawn or client-side mount is needed.
        scene.broadcast(p -> send(p, new WrapperPlayServerSpawnLivingEntity(id, uuid, EntityTypes.SQUID,
                start, 0, 0, 0, Vector3d.zero(), List.of())));
        scene.animate(DURATION, tick -> {
            double height = BASE + 0.5 * tick;
            Vector3d pos = position(scene.at(0, height + SEAT, 0));
            scene.broadcast(p -> send(p, new WrapperPlayServerEntityTeleport(id, pos, 0, 0, false)));
            scene.particle(scene.at(0, height - 0.2, 0), Effect.FLAME);
            if (tick == DURATION) scene.explode(scene.at(0, height + 0.5, 0));
        });
    }
}
