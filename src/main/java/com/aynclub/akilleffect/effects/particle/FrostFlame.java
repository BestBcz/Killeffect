package com.aynclub.akilleffect.effect.particle;

import org.bukkit.inventory.ItemStack;

import org.bukkit.Material;

import com.aynclub.akilleffect.Main;
import com.aynclub.akilleffect.effect.MainEffectKill;
import com.aynclub.akilleffect.utils.Particle;
import com.aynclub.akilleffect.utils.User;
import org.bukkit.Effect;
import org.bukkit.Location;
import org.bukkit.scheduler.BukkitRunnable;

import java.util.ArrayList;
import java.util.Arrays;

public class FrostFlame extends MainEffectKill {

    public FrostFlame() {
        super("frostflame", "&b冰焰", new ArrayList<>(Arrays.asList("&7五道火焰环绕击杀点升起，", "&7在上方汇聚消散。")), new ItemStack(Material.PACKED_ICE));
    }

    @Override
    public void update(User user) {
        Location loc = user.getPlayer().getLocation();
        new BukkitRunnable() {
            double t = 0.0D;

            public void run() {
                t += 0.3;
                for (double phi = 0.0D; phi <= 6; phi += 1.5) {
                    double x = 0.11D * (12.5 - t) * Math.cos(t + phi);
                    double y = 0.23D * t;
                    double z = 0.11D * (12.5 - t) * Math.sin(t + phi);
                    Particle.play(loc.clone().add(x, y, z), Effect.FLAME);
                }
                if (t >= 12.5) cancel();
            }
        }.runTaskTimer(Main.getInstance(), 1L, 1L);
    }
}
