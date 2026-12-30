package com.aynclub.akilleffect.effect.item;

import org.bukkit.Effect;
import org.bukkit.Material;

public class DropDiamond extends DropEffect {
    public DropDiamond() {
        super("dropdiamond", "&b钻石雨", Material.DIAMOND, Effect.COLOURED_DUST,
                "&7让钻石从击杀点四散飞出。", "&7胜利时更加耀眼。");
    }
}

