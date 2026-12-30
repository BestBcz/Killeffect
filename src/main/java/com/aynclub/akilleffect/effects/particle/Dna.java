package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import com.github.retrooper.packetevents.protocol.particle.Particle;
import com.github.retrooper.packetevents.protocol.particle.type.ParticleTypes;
import com.github.retrooper.packetevents.util.Vector3f;
import org.bukkit.Effect;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

public final class Dna extends LocalEffect {
    public Dna() {
        super("dna", "&b基因双螺旋", new ItemStack(Material.DOUBLE_PLANT),
                "&7两股火焰沿攻击方向交织前行，", "&7红粉和水纹连接两条螺旋。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        Particle<?> wake = new Particle<>(ParticleTypes.FISHING);
        Vector3f still = new Vector3f(0, 0, 0);
        scene.frames(80, 1, tick -> {
            for (int j = tick * 3; j < tick * 3 + 3; j++) {
                int step = j % 76; // Repeat from the kill point after reaching 15 blocks.
                double angle = step * Math.PI / 30, d = step * 0.2;
                double side = 1.5 * Math.cos(angle), rise = 1.5 * Math.sin(angle);
                scene.particle(scene.along(side, 1 - rise, d), Effect.FLAME);
                scene.particle(scene.along(-side, 1 + rise, d), Effect.FLAME);
                if (step % 10 != 0) continue;
                for (int i = 1; i <= 15; i++) {
                    double x = side * i / 15, y = rise * i / 15;
                    scene.dust(scene.along(-x, 1 + y, d), 0xef2328);
                    scene.particle(scene.along(x, 1 - y, d), wake, still, 0, 1);
                }
            }
        });
    }
}
