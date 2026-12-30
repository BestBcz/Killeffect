package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

public final class BloodHelix extends LocalEffect {
    public BloodHelix() {
        super("bloodhelix", "&c血色螺旋", new ItemStack(Material.REDSTONE_TORCH_ON),
                "&7两条红色螺旋在上方收拢，", "&7整座螺旋每三刻旋转一次。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        scene.frames(24, 3, frame -> {
            double phase = (frame + 1) * Math.PI / 8;
            for (int i = 0; i < 32; i++) {
                double angle = i * Math.PI / 16, radius = 0.2 * (2 * Math.PI - angle);
                double x = radius * Math.cos(angle + phase), z = radius * Math.sin(angle + phase);
                scene.dust(scene.at(x, angle / 2, z), 0xec1424);
                scene.dust(scene.at(-x, angle / 2, -z), 0xec1424);
            }
        });
    }
}
