package com.aynclub.akilleffect.effect;

import com.aynclub.akilleffect.Main;
import com.aynclub.akilleffect.utils.MatchAudience;
import com.aynclub.akilleffect.utils.User;
import com.github.retrooper.packetevents.PacketEvents;
import com.github.retrooper.packetevents.protocol.particle.Particle;
import com.github.retrooper.packetevents.protocol.particle.type.ParticleTypes;
import com.github.retrooper.packetevents.util.Vector3d;
import com.github.retrooper.packetevents.util.Vector3f;
import com.github.retrooper.packetevents.wrapper.PacketWrapper;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerDestroyEntities;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerParticle;
import io.github.retrooper.packetevents.util.SpigotReflectionUtil;
import org.bukkit.Bukkit;
import org.bukkit.Effect;
import org.bukkit.Location;
import org.bukkit.Sound;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.scheduler.BukkitTask;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Set;
import java.util.function.Consumer;
import java.util.function.IntConsumer;
import java.util.logging.Level;

/** One viewer list, set of virtual entity IDs and lifetime per kill, all on the server thread. */
public abstract class LocalEffect extends MainEffectKill {
    private final Set<Scene> active = new HashSet<>();

    protected LocalEffect(String id, String title, ItemStack icon, String... lore) {
        super(id, title, new ArrayList<>(List.of(lore)), icon);
    }

    @Override
    public final void update(User user) {
        update(user, null);
    }

    @Override
    public final void update(User user, User killer) {
        Player victim = user.getPlayer();
        if (victim == null) return;
        Location origin = victim.getLocation();
        MatchAudience match = MatchAudience.capture(victim);
        List<Player> viewers;
        if (match != null) {
            viewers = match.getPlayers(origin);
        } else {
            // Standalone Spigot has no match provider. Never fall back to a world broadcast on Micet.
            if (Bukkit.getPluginManager().getPlugin("MicetPvP") != null) return;
            viewers = new ArrayList<>(origin.getWorld().getPlayers());
            viewers.removeIf(p -> p.getLocation().distanceSquared(origin) > 128 * 128);
        }
        if (viewers.isEmpty()) return;

        Scene scene = new Scene(origin, match, viewers, killer == null ? null : killer.getPlayer());
        try {
            play(scene, victim);
        } finally {
            if (scene.task == null) scene.close();
        }
    }

    protected abstract void play(Scene scene, Player victim);

    @Override
    public final void shutdown() {
        for (Scene scene : List.copyOf(active)) scene.close();
    }

    protected static Vector3d position(Location loc) {
        return new Vector3d(loc.getX(), loc.getY(), loc.getZ());
    }

    protected static void send(Player viewer, PacketWrapper<?> packet) {
        PacketEvents.getAPI().getPlayerManager().sendPacket(viewer, packet);
    }

    public final class Scene {
        private final Location origin;
        private final double forwardX, forwardZ;
        private final MatchAudience match;
        private final List<Player> viewers;
        private final List<Integer> entities = new ArrayList<>();
        private BukkitTask task;
        private int age;

        private Scene(Location origin, MatchAudience match, List<Player> viewers, Player killer) {
            this.origin = origin;
            this.match = match;
            this.viewers = viewers;

            // Freeze the horizontal line of attack before either player moves or respawns.
            Location source = killer != null && killer.getWorld() == origin.getWorld() ? killer.getLocation() : origin;
            double dx = origin.getX() - source.getX(), dz = origin.getZ() - source.getZ();
            double length = Math.hypot(dx, dz);
            double yaw = Math.toRadians(source.getYaw());
            forwardX = length > 1e-6 ? dx / length : -Math.sin(yaw);
            forwardZ = length > 1e-6 ? dz / length : Math.cos(yaw);
        }

        public Location at(double x, double y, double z) {
            return origin.clone().add(x, y, z);
        }

        public Location along(double side, double height, double forward) {
            return at(forwardX * forward + forwardZ * side, height, forwardZ * forward - forwardX * side);
        }

        public int entityId() {
            int id = SpigotReflectionUtil.generateEntityId(origin.getWorld());
            entities.add(id);
            return id;
        }

        public void broadcast(Consumer<Player> action) {
            for (Iterator<Player> it = viewers.iterator(); it.hasNext();) {
                Player viewer = it.next();
                try {
                    action.accept(viewer);
                } catch (RuntimeException error) {
                    it.remove();
                    destroy(viewer);
                    if (viewer.isOnline()) {
                        Main.getInstance().getLogger().log(Level.WARNING, "Cannot show effect " + getName(), error);
                    }
                }
            }
        }

        public void particle(Location loc, Effect type) {
            broadcast(p -> p.spigot().playEffect(loc, type, 0, 0, 0, 0, 0, 0, 1, 128));
        }

        public void particle(Location loc, Particle<?> particle, Vector3f offset, float speed, int count) {
            Vector3d pos = position(loc);
            broadcast(p -> send(p, new WrapperPlayServerParticle(particle, true, pos, offset, speed, count)));
        }

        public void dust(Location loc, int rgb) {
            // In 1.8 a zero count selects a single colored particle. Zero red means default red.
            float red = Math.max(1, (rgb >> 16) & 255) / 255f;
            Vector3f color = new Vector3f(red, ((rgb >> 8) & 255) / 255f, (rgb & 255) / 255f);
            particle(loc, new Particle<>(ParticleTypes.DUST), color, 1, 0);
        }

        public void explode(Location loc) {
            particle(loc, Effect.EXPLOSION_HUGE);
            broadcast(p -> p.playSound(loc, Sound.EXPLODE, 4.0F, 0.7F));
        }

        /** Frame zero runs at the kill. All subsequent frames share the scene's one task. */
        public void frames(int count, int interval, IntConsumer frame) {
            frame.accept(0);
            if (count > 1) {
                animate((count - 1) * interval, tick -> {
                    if (tick % interval == 0) frame.accept(tick / interval);
                });
            }
        }

        public void animate(int duration, IntConsumer frame) {
            if (viewers.isEmpty()) return;
            task = Bukkit.getScheduler().runTaskTimer(Main.getInstance(), () -> {
                try {
                    viewers.removeIf(p -> {
                        boolean present = match == null
                                ? p.isOnline() && p.getWorld() == origin.getWorld()
                                : match.contains(p, origin.getWorld());
                        if (!present) destroy(p);
                        return !present;
                    });
                    if (!viewers.isEmpty()) frame.accept(++age);
                } catch (RuntimeException error) {
                    close();
                    throw error;
                }
                if (age >= duration || viewers.isEmpty()) close();
            }, 1L, 1L);
            active.add(this);
        }

        private void destroy(Player viewer) {
            if (entities.isEmpty() || !viewer.isOnline()) return;
            try {
                send(viewer, new WrapperPlayServerDestroyEntities(entities.stream().mapToInt(Integer::intValue).toArray()));
            } catch (RuntimeException ignored) {
                // A closing connection must not prevent cleanup for remaining viewers.
            }
        }

        private void close() {
            if (task != null) task.cancel();
            active.remove(this);
            viewers.forEach(this::destroy);
            viewers.clear();
        }
    }
}
