package com.aynclub.akilleffect.effect.color;

import com.aynclub.akilleffect.effect.LocalEffect;
import com.aynclub.akilleffect.utils.ItemsUtils;
import com.aynclub.akilleffect.utils.inventory.Heads;
import org.bukkit.Effect;
import org.bukkit.Location;
import org.bukkit.entity.Player;

public final class Black2 extends LocalEffect {
    public Black2() {
        super("black2", "&8浓烟环", ItemsUtils.getSkull(Heads.Blacksoup.getTexture()),
                "&7半径四格的浓烟在脚下散开，", "&7击杀点上方同时升起一团浓烟。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        Location center = scene.at(0, 2, 0);
        for (int i = 0; i < 30; i++) {
            double angle = 2 * Math.PI * i / 30;
            scene.particle(scene.at(4 * Math.cos(angle), 0, 4 * Math.sin(angle)), Effect.LARGE_SMOKE);
        }
        // Identical origin, no scatter: the original 30 center emissions fit in one packet.
        scene.broadcast(p -> p.spigot().playEffect(center, Effect.LARGE_SMOKE, 0, 0, 0, 0, 0, 0, 30, 128));
    }
}
