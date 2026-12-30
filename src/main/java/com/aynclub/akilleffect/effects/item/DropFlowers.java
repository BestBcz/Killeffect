package com.aynclub.akilleffect.effect.item;

import org.bukkit.Effect;
import org.bukkit.Material;

public class DropFlowers extends DropEffect {
    public DropFlowers() {
        super("dropflowers", "&d鲜花绽放", Material.RED_ROSE, Effect.COLOURED_DUST,
                "&7让鲜花在击杀点绽放散落。", "&7适合温柔又醒目的收尾。");
    }
}
