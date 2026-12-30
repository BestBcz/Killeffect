package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import org.bukkit.Effect;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

public final class SmokePulse extends LocalEffect {
    public SmokePulse() {
        super("circle", "&7烟云脉冲", new ItemStack(Material.SULPHUR),
                "&7脚下连续喷出五轮烟云，", "&7白雾和灰烟交叠散开。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        Location center = scene.at(0, 0, 0);
        // The pinned PacketEvents SMOKE maps to 1.8's "take" (40). Use Spigot's "smoke" (11).
        scene.frames(5, 2, frame -> scene.broadcast(p -> {
            p.spigot().playEffect(center, Effect.CLOUD, 0, 0, 0.3f, 0.3f, 0.3f, 0.1f, 100, 128);
            p.spigot().playEffect(center, Effect.PARTICLE_SMOKE, 0, 0, 0.3f, 0.3f, 0.3f, 0.1f, 100, 128);
        }));
    }
}
