package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import com.github.retrooper.packetevents.util.Vector3f;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

public final class BloodBloom extends LocalEffect {
    public BloodBloom() {
        super("bloodbloom", "&c血色绽放", new ItemStack(Material.NETHER_STALK),
                "&7深浅两股红粉盘旋上升，", "&7在顶端汇聚后绽开红色碎片。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        scene.frames(19, 1, tick -> {
            if (tick == 18) {
                scene.particle(scene.at(0, 2.85, 0), ParticleBurst.fragment(Material.REDSTONE, 0),
                        new Vector3f(0.1f, 0.1f, 0.1f), 0.085f, 28);
                return;
            }
            for (int i = tick * 3; i < tick * 3 + 3; i++) {
                double progress = i / 53.0, angle = progress * 2.8 * Math.PI;
                double radius = 1.26 * (1 - progress), y = 0.12 + 2.74 * progress;
                double x = radius * Math.cos(angle), z = radius * Math.sin(angle);
                scene.dust(scene.at(x, y, z), 0xaf1025);
                scene.dust(scene.at(-x, y, -z), 0xfa3b35);
            }
        });
    }
}
