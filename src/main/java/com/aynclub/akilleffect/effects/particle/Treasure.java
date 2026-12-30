package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import com.github.retrooper.packetevents.protocol.particle.Particle;
import com.github.retrooper.packetevents.protocol.particle.type.ParticleTypes;
import com.github.retrooper.packetevents.util.Vector3f;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

import java.util.concurrent.ThreadLocalRandom;

public final class Treasure extends LocalEffect {
    private static final Material[] LOOT = {Material.DIAMOND, Material.GOLD_INGOT, Material.IRON_INGOT, Material.EMERALD};

    public Treasure() {
        super("treasure", "&6宝藏爆裂", new ItemStack(Material.CHEST),
                "&7钻石、金锭、铁锭和绿宝石碎片向上飞散，", "&7随后亮起一圈金色星光。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        ThreadLocalRandom random = ThreadLocalRandom.current();
        for (Material material : LOOT) {
            Particle<?> fragment = ParticleBurst.fragment(material, 0);
            for (int j = 0; j < 12; j++) {
                double angle = random.nextDouble(2 * Math.PI), speed = random.nextDouble(0.06, 0.165);
                Location start = scene.at(random.nextDouble(-0.18, 0.18), random.nextDouble(0.55, 1),
                        random.nextDouble(-0.18, 0.18));
                Vector3f velocity = new Vector3f((float) (speed * Math.cos(angle)),
                        (float) random.nextDouble(0.12, 0.3), (float) (speed * Math.sin(angle)));
                scene.particle(start, fragment, velocity, 1, 0);
            }
        }
        scene.animate(4, tick -> {
            if (tick != 4) return;
            Particle<?> spark = new Particle<>(ParticleTypes.FIREWORK);
            Vector3f rise = new Vector3f(0, 0.05f, 0);
            for (int i = 0; i < 24; i++) {
                double angle = i * Math.PI / 12;
                Location loc = scene.at(Math.cos(angle), 0.8, Math.sin(angle));
                // Native sparks are white in 1.8. Add a gold point at the foot of each spark.
                scene.dust(loc, 0xffd65a);
                scene.particle(loc, spark, rise, 1, 0);
            }
        });
    }
}
