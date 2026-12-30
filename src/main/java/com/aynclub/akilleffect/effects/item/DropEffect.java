package com.aynclub.akilleffect.effect.item;

import com.aynclub.akilleffect.Main;
import com.aynclub.akilleffect.effect.MainEffectKill;
import com.aynclub.akilleffect.utils.ItemFactory;
import com.aynclub.akilleffect.utils.Particle;
import com.aynclub.akilleffect.utils.User;
import org.bukkit.Bukkit;
import org.bukkit.Effect;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.entity.Item;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.util.Vector;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;

public abstract class DropEffect extends MainEffectKill {
    private final Set<Item> active = new HashSet<>();
    private final Material material;
    private final Effect particle;

    protected DropEffect(String id, String title, Material material, Effect particle, String... lore) {
        super(id, title, new ArrayList<>(List.of(lore)), new ItemStack(material));
        this.material = material;
        this.particle = particle;
    }

    @Override
    public final void update(User user) {
        Player victim = user.getPlayer();
        if (victim == null) return;
        Location origin = victim.getLocation();
        ThreadLocalRandom random = ThreadLocalRandom.current();
        // Keep vanilla collisions and give every kill its own 50-tick cleanup window.
        List<Item> batch = new ArrayList<>(30);
        Bukkit.getScheduler().runTaskLater(Main.getInstance(), () -> {
            for (Item item : batch) {
                active.remove(item);
                if (!item.isDead()) {
                    Location end = item.getLocation();
                    item.remove();
                    Particle.play(end, particle);
                }
            }
        }, 50L);
        for (int i = 0; i < 30; i++) {
            // Distinct metadata prevents the server from merging nearby drops.
            ItemStack stack = ItemFactory.create(material, (byte) 0, UUID.randomUUID().toString());
            Item item = origin.getWorld().dropItem(origin, stack);
            item.setPickupDelay(Integer.MAX_VALUE);
            batch.add(item);
            active.add(item);
            item.setVelocity(new Vector(random.nextDouble() - 0.5, random.nextDouble() / 2, random.nextDouble() - 0.5));
        }
    }

    @Override
    public final void shutdown() {
        active.forEach(Item::remove);
        active.clear();
    }
}
