package com.aynclub.akilleffect.effect.item;

import org.bukkit.Effect;
import org.bukkit.Material;

public class DropSoup extends DropEffect {
    public DropSoup() {
        super("dropsoup", "&c蘑菇汤喷洒", Material.MUSHROOM_SOUP, Effect.CLOUD,
                "&7在敌人倒下的位置喷出一圈蘑菇汤。", "&7短暂展示后会自动消失。");
    }
}
