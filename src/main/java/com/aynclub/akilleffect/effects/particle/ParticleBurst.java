package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import com.github.retrooper.packetevents.protocol.particle.Particle;
import com.github.retrooper.packetevents.protocol.particle.data.ParticleItemStackData;
import com.github.retrooper.packetevents.protocol.particle.type.ParticleTypes;
import com.github.retrooper.packetevents.util.Vector3f;
import io.github.retrooper.packetevents.util.SpigotConversionUtil;
import org.bukkit.Effect;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

import java.util.List;

/** Instant effects share the same origin and use one packet per material or particle type. */
public final class ParticleBurst extends LocalEffect {
    private interface Layer {
        void emit(Scene scene, Location center);
    }

    private final Layer[] layers;

    private ParticleBurst(String id, String title, Material icon, String description, Layer... layers) {
        super(id, title, new ItemStack(icon), "&7" + description);
        this.layers = layers;
    }

    @Override
    protected void play(Scene scene, Player victim) {
        Location center = scene.at(0, 1, 0);
        for (Layer layer : layers) layer.emit(scene, center);
    }

    // Bukkit's 1.8 ITEM_BREAK only supplies the ID. The client also expects the damage/color.
    static Particle<?> fragment(Material material, int data) {
        ItemStack stack = new ItemStack(material, 1, (short) data);
        return new Particle<>(ParticleTypes.ITEM, new ParticleItemStackData(SpigotConversionUtil.fromBukkitItemStack(stack)));
    }

    private static Layer burst(Particle<?> particle, int count, float spread, float speed) {
        Vector3f offset = new Vector3f(spread, spread, spread);
        return (scene, center) -> scene.particle(center, particle, offset, speed, count);
    }

    private static Layer fragments(Material material, int data, int count, float spread) {
        return burst(fragment(material, data), count, spread, 0.1f);
    }

    private static Layer fragments(Material material) {
        return fragments(material, 0, 50, 0.3f);
    }

    public static List<ParticleBurst> createEffects() {
        return List.of(
                new ParticleBurst("enchanted", "&5附魔符文", Material.ENCHANTED_BOOK, "附魔符文在击杀点四周闪现。",
                        burst(new Particle<>(ParticleTypes.ENCHANT), 500, 0.5f, 0.1f)),
                new ParticleBurst("ender", "&5末影", Material.ENDER_PEARL, "紫色传送粒子裹着末地石碎片散开。",
                        burst(new Particle<>(ParticleTypes.PORTAL), 50, 0.1f, 0.1f),
                        fragments(Material.ENDER_STONE)),
                new ParticleBurst("water", "&b水波", Material.WATER_BUCKET, "一簇水纹在空中散开。",
                        burst(new Particle<>(ParticleTypes.FISHING), 100, 0.5f, 0.1f)),
                new ParticleBurst("cloud", "&f白云", Material.FEATHER, "一团白云从击杀点向外涌出。",
                        burst(new Particle<>(ParticleTypes.CLOUD), 100, 0, 0.1f)),
                new ParticleBurst("cold", "&b寒霜", Material.ICE, "蓝色玻璃和冰晶碎片伴着冷雾飞散。",
                        fragments(Material.STAINED_GLASS, 3, 50, 0.3f),
                        fragments(Material.STAINED_GLASS, 11, 50, 0.3f), fragments(Material.ICE),
                        burst(new Particle<>(ParticleTypes.CLOUD), 30, 0, 0.1f)),
                new ParticleBurst("blood", "&4鲜血", Material.REDSTONE_BLOCK, "红石碎片和深红粉尘同时炸开。",
                        fragments(Material.REDSTONE, 0, 280, 0.2f),
                        (scene, center) -> scene.broadcast(p -> p.spigot().playEffect(center, Effect.TILE_DUST,
                                Material.REDSTONE_BLOCK.getId(), 0, 0.2f, 0.2f, 0.2f, 0.1f, 280, 128))),
                new ParticleBurst("rainbowburst", "&d彩虹爆裂", Material.FIREWORK_CHARGE, "七种颜色的羊毛碎片同时向四周飞散。",
                        fragments(Material.WOOL, 14, 20, 0.5f), fragments(Material.WOOL, 1, 20, 0.5f),
                        fragments(Material.WOOL, 4, 20, 0.5f), fragments(Material.WOOL, 5, 20, 0.5f),
                        fragments(Material.WOOL, 3, 20, 0.5f), fragments(Material.WOOL, 11, 20, 0.5f),
                        fragments(Material.WOOL, 10, 20, 0.5f)),
                new ParticleBurst("fish", "&3鱼群", Material.RAW_FISH, "四种鱼的碎片随水纹一同跃起。",
                        fragments(Material.RAW_FISH, 0, 20, 0.3f), fragments(Material.RAW_FISH, 1, 20, 0.3f),
                        fragments(Material.RAW_FISH, 2, 20, 0.3f), fragments(Material.RAW_FISH, 3, 20, 0.3f),
                        burst(new Particle<>(ParticleTypes.FISHING), 100, 0.3f, 0.05f)),
                new ParticleBurst("christmas", "&a圣诞节", Material.SNOW_BLOCK, "雪块、红羊毛、小麦和苹果碎片飞散。",
                        fragments(Material.SNOW_BLOCK), fragments(Material.WOOL, 14, 50, 0.3f),
                        fragments(Material.WHEAT), fragments(Material.APPLE)),
                new ParticleBurst("halloween", "&6万圣节", Material.PUMPKIN, "南瓜和枯枝碎片在击杀点迸开。",
                        fragments(Material.PUMPKIN), fragments(Material.DEAD_BUSH)),
                new ParticleBurst("valentinesday", "&d情人节", Material.RED_ROSE, "爱心从红色玻璃和羊毛碎片间升起。",
                        burst(new Particle<>(ParticleTypes.HEART), 10, 0.3f, 0.1f),
                        fragments(Material.STAINED_GLASS_PANE, 14, 50, 0.3f),
                        fragments(Material.WOOL, 14, 50, 0.3f))
        );
    }
}
