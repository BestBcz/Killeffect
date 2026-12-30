package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import org.bukkit.Effect;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

import java.util.concurrent.ThreadLocalRandom;

public final class Disco extends LocalEffect {
    private static final int[] COLORS = {0xff6345, 0xffd747, 0x77ffba, 0x5adbff, 0xa08bff};
    private static final double HEIGHT = 3.5;

    public Disco() {
        super("disco", "&d迪斯科", new ItemStack(Material.GLOWSTONE),
                "&7空中的火球投下五道彩光，", "&7光束绕击杀点扫过地面，共十二轮。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        scene.frames(12, 7, frame -> {
            for (int i = 0; i < COLORS.length; i++) {
                double angle = 2 * Math.PI * i / COLORS.length + 0.43 * frame;
                double x = 3 * Math.cos(angle), z = 3 * Math.sin(angle);
                for (int k = 1; k <= 15; k++) {
                    double t = k / 15.0;
                    scene.dust(scene.at(x * t, HEIGHT * (1 - t), z * t), COLORS[i]);
                }
            }
            ThreadLocalRandom random = ThreadLocalRandom.current();
            for (int i = 0; i < 18; i++) {
                double angle = random.nextDouble(2 * Math.PI), u = random.nextDouble(-1, 1);
                double r = 0.42 * Math.sqrt(1 - u * u);
                scene.particle(scene.at(r * Math.cos(angle), HEIGHT + 0.42 * u, r * Math.sin(angle)), Effect.FLAME);
            }
        });
    }
}
