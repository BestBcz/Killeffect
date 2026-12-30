package com.aynclub.akilleffect.effect.special;

import com.aynclub.akilleffect.effect.LocalEffect;
import com.aynclub.akilleffect.utils.ItemsUtils;
import com.aynclub.akilleffect.utils.inventory.Heads;
import com.github.retrooper.packetevents.PacketEvents;
import com.github.retrooper.packetevents.protocol.entity.data.EntityData;
import com.github.retrooper.packetevents.protocol.entity.data.EntityDataTypes;
import com.github.retrooper.packetevents.protocol.entity.type.EntityTypes;
import com.github.retrooper.packetevents.protocol.nbt.NBTCompound;
import com.github.retrooper.packetevents.protocol.nbt.NBTList;
import com.github.retrooper.packetevents.protocol.nbt.NBTString;
import com.github.retrooper.packetevents.protocol.player.ClientVersion;
import com.github.retrooper.packetevents.protocol.player.Equipment;
import com.github.retrooper.packetevents.protocol.player.EquipmentSlot;
import com.github.retrooper.packetevents.protocol.player.TextureProperty;
import com.github.retrooper.packetevents.util.Vector3d;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerEntityEquipment;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerSpawnLivingEntity;
import io.github.retrooper.packetevents.util.SpigotConversionUtil;
import org.bukkit.Effect;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;

public final class Satan extends LocalEffect {
    public Satan() {
        super("satan", "&c撒旦", ItemsUtils.getSkull(Heads.DEVIL.getTexture()),
                "&7让对手的头颅悬在浓烟下，", "&7火焰和熔岩会持续五秒。");
    }

    @Override
    protected void play(Scene scene, Player victim) {
        int id = scene.entityId();
        UUID uuid = UUID.randomUUID();
        Vector3d pos = position(scene.at(0, 0, 0));
        String label = "§c§l" + victim.getName() + " Fall asleep! :)";
        Equipment helmet = helmet(victim);
        scene.broadcast(viewer -> {
            // A named invisible armor stand translates to a text-only hologram on 1.7.
            boolean legacy = PacketEvents.getAPI().getPlayerManager().getClientVersion(viewer)
                    .isOlderThan(ClientVersion.V_1_8);
            List<EntityData<?>> metadata = new ArrayList<>();
            metadata.add(new EntityData<>(0, EntityDataTypes.BYTE, (byte) 0x20)); // invisible
            metadata.add(new EntityData<>(2, EntityDataTypes.STRING, label));
            metadata.add(new EntityData<>(3, EntityDataTypes.BYTE, (byte) 1));
            if (!legacy) metadata.add(new EntityData<>(10, EntityDataTypes.BYTE, (byte) 0x0a)); // no gravity or base
            send(viewer, new WrapperPlayServerSpawnLivingEntity(id, uuid,
                    legacy ? EntityTypes.ZOMBIE : EntityTypes.ARMOR_STAND, pos, 0, 0, 0, Vector3d.zero(), metadata));
            send(viewer, new WrapperPlayServerEntityEquipment(id, List.of(helmet)));
        });
        scene.animate(100, tick -> {
            ThreadLocalRandom r = ThreadLocalRandom.current();
            for (int i = 0; i < 8; i++) {
                scene.particle(scene.at(r.nextDouble(-1, 1), 3, r.nextDouble(-1, 1)), Effect.LARGE_SMOKE);
            }
            for (int i = 0; i < 3; i++) {
                scene.particle(scene.at(r.nextDouble(-0.8, 0.8), 2.5, r.nextDouble(-0.8, 0.8)),
                        i == 2 ? Effect.LAVADRIP : Effect.FLAME);
            }
        });
    }

    private static Equipment helmet(Player victim) {
        // Reuse the login profile if available. Never fetch a skin on the main thread.
        var head = SpigotConversionUtil.fromBukkitItemStack(new ItemStack(Material.SKULL_ITEM, 1, (short) 3));
        NBTCompound owner = new NBTCompound();
        owner.setTag("Name", new NBTString(victim.getName()));
        owner.setTag("Id", new NBTString(victim.getUniqueId().toString()));
        var user = PacketEvents.getAPI().getPlayerManager().getUser(victim);
        if (user != null) {
            for (TextureProperty property : user.getProfile().getTextureProperties()) {
                if (!"textures".equals(property.getName())) continue;
                NBTCompound texture = new NBTCompound();
                texture.setTag("Value", new NBTString(property.getValue()));
                if (property.getSignature() != null) texture.setTag("Signature", new NBTString(property.getSignature()));
                NBTList<NBTCompound> textures = NBTList.createCompoundList();
                textures.addTag(texture);
                NBTCompound properties = new NBTCompound();
                properties.setTag("textures", textures);
                owner.setTag("Properties", properties);
                break;
            }
        }
        head.getOrCreateTag().setTag("SkullOwner", owner);
        return new Equipment(EquipmentSlot.HELMET, head);
    }
}
