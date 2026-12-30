package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import org.bukkit.Effect;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

public final class Vortex extends LocalEffect {
    public Vortex() {
        super("vortex", "&6火焰漩涡", new ItemStack(Material.FIREBALL),
                "&7四股火焰沿攻击方向旋转，", "&7从击杀点向前延伸约十二格。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        scene.frames(80, 1, tick -> {
            for (int j = tick * 3; j < tick * 3 + 3; j++) {
                for (int arm = 0; arm < 4; arm++) {
                    double angle = j * Math.PI / 16 + arm * Math.PI / 2;
                    scene.particle(scene.along(2 * Math.cos(angle), 1 - 2 * Math.sin(angle), j * 0.05), Effect.FLAME);
                }
            }
        });
    }
}
