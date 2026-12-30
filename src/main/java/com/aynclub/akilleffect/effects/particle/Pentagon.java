package com.aynclub.akilleffect.effect.particle;

import com.aynclub.akilleffect.effect.LocalEffect;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.block.Block;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

public final class Pentagon extends LocalEffect {
    private static final int DRAW_TICKS = 8;
    private static final int HOLD_TICKS = 60;
    private static final double STEP = 2 * Math.PI / 5;

    public Pentagon() {
        super("pentagon", "&6五芒星阵", new ItemStack(Material.NETHER_STAR),
                "&7脚下先画红色五芒星，再勾出金边。", "&7完整的星阵在地面停留三秒。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        Location base = ground(scene.at(0, 0, 0)).add(0, 0.1, 0);
        scene.frames(DRAW_TICKS + HOLD_TICKS, 1, tick -> {
            // Refresh a quarter of each line per tick to keep the full figure visible.
            for (int i = 0; i < 5; i++) {
                if (tick < 4 || tick >= DRAW_TICKS) line(scene, base, i, i + 2, 12, tick % 4, 0xf21d28);
                if (tick >= 4) line(scene, base, i, i + 1, 8, tick % 4, 0xffcb42);
            }
        });
    }

    private static Location ground(Location feet) {
        // A jump or knockback can leave the victim airborne. Stay on this arena's floor,
        // never project through the void onto a distant arena below.
        int top = Math.min(feet.getBlockY(), feet.getWorld().getMaxHeight() - 1);
        for (int y = top; y >= 0 && y >= feet.getBlockY() - 8; y--) {
            Block block = feet.getWorld().getBlockAt(feet.getBlockX(), y, feet.getBlockZ());
            Material type = block.getType();
            if (!type.isSolid()) continue;
            boolean slab = type == Material.STEP || type == Material.WOOD_STEP || type == Material.STONE_SLAB2;
            double height = slab && (block.getData() & 8) == 0 ? 0.5 : 1;
            feet.setY(Math.min(feet.getY(), y + height));
            break;
        }
        return feet;
    }

    private static void line(Scene scene, Location base, int from, int to, int samples, int quarter, int color) {
        double x = 2.48 * Math.sin(from * STEP), z = -2.48 * Math.cos(from * STEP);
        double dx = 2.48 * Math.sin(to * STEP) - x, dz = -2.48 * Math.cos(to * STEP) - z;
        for (int i = quarter * samples / 4; i < (quarter + 1) * samples / 4; i++) {
            scene.dust(base.clone().add(x + dx * i / samples, 0, z + dz * i / samples), color);
        }
    }
}
