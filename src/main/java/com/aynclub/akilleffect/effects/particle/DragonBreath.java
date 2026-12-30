package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import org.bukkit.Effect;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

import java.util.concurrent.ThreadLocalRandom;

public final class DragonBreath extends LocalEffect {
    public DragonBreath() {
        super("dragon", "&6龙息", new ItemStack(Material.BLAZE_POWDER),
                "&7八股火焰从击杀点喷出，", "&7沿攻击方向向前散开。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        ThreadLocalRandom random = ThreadLocalRandom.current();
        double[] side = new double[8], rise = new double[8];
        for (int i = 0; i < side.length; i++) {
            double slope = random.nextDouble(-0.11, 0.11), angle = random.nextDouble(2 * Math.PI);
            side[i] = slope * Math.sin(angle);
            rise[i] = slope * Math.cos(angle);
        }
        scene.frames(12, 1, tick -> {
            for (int j = 2 * tick; j < 2 * tick + 2; j++) {
                double d = 3.4 * j / 23;
                for (int i = 0; i < side.length; i++) {
                    scene.particle(scene.along(side[i] * d * d, 1 + 0.12 * d + rise[i] * d * d, d), Effect.FLAME);
                }
            }
        });
    }
}
