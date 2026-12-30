"""Run from a built Killeffect worktree. Compile a test-only match provider in a temporary folder."""
import argparse
import gzip
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import io
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
import zipfile

FIXTURE = """
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.event.inventory.ClickType;
import org.bukkit.event.inventory.InventoryAction;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryType;

public final class TestMatch extends JavaPlugin {
    private static final String[] REVIEWED = {"pentagon", "dragon", "dna", "treasure", "bloodhelix",
            "bloodbloom", "disco", "vortex", "circle", "enchanted", "ender", "water", "cloud", "cold",
            "blood", "rainbowburst", "fish", "christmas", "halloween", "valentinesday"};
    private String excluded, departed;
    public TestMatch getMatchHandler() { return this; }
    public Object getMatchPlayingOrSpectating(Player player) {
        return player.getName().equals(excluded) || player.getName().equals(departed) ? null : this;
    }
    private void report(String text) {
        for (Player p : getServer().getOnlinePlayers()) p.sendMessage(text);
    }
    private void checkMenu(Player player, Object user, java.util.Map<?, ?> effects) throws ReflectiveOperationException {
        int listeners = InventoryClickEvent.getHandlerList().getRegisteredListeners().length;
        int slot = 9;
        var selected = user.getClass().getMethod("getEffectKill");
        if (selected.invoke(user) != effects.get("lightning")) throw new IllegalStateException("Changed default");
        var clear = user.getClass().getMethod("setEffectKill", selected.getReturnType());
        var reload = user.getClass().getClassLoader().loadClass("com.aynclub.akilleffect.managers.FlatFile")
                .getMethod("getValue", java.util.UUID.class);
        var names = java.util.Map.of("rainbow", "彩虹", "rainbowburst", "彩虹爆裂", "frostflame", "冰焰",
                "bloodhelix", "血色螺旋", "bloodbloom", "血色绽放");
        var ids = new java.util.ArrayList<>(java.util.List.of("dropsoup", "dropdiamond", "dropflowers", "heart",
                "wave", "frostflame", "tnt", "tntbreak", "woolbreak", "redstone", "firework", "rainbow",
                "spiral", "tornado", "snowfall", "lightning", "thunder", "music", "firetrail", "enderdragon",
                "squid", "satan", "meteorite", "black2"));
        java.util.Collections.addAll(ids, REVIEWED);
        if (!effects.keySet().equals(java.util.Set.copyOf(ids))) throw new IllegalStateException("Bad IDs");
        for (String id : ids) {
            player.performCommand("killeffect");
            var menu = player.getOpenInventory().getTopInventory();
            if (menu.getSize() != 54 || menu.getItem(53) != null) throw new IllegalStateException("Bad menu size");
            String title = org.bukkit.ChatColor.stripColor(menu.getItem(slot).getItemMeta().getDisplayName());
            if (names.containsKey(id) && !title.equals("[选择] " + names.get(id) + " (" + id + ")"))
                throw new IllegalStateException("Bad label " + title);
            var click = new InventoryClickEvent(player.getOpenInventory(), InventoryType.SlotType.CONTAINER,
                    slot++, ClickType.LEFT, InventoryAction.PICKUP_ALL);
            getServer().getPluginManager().callEvent(click);
            if (!click.isCancelled() || selected.invoke(user) != effects.get(id))
                throw new IllegalStateException("Could not select " + id);
            clear.invoke(user, (Object) null);
            reload.invoke(null, player.getUniqueId());
            if (selected.invoke(user) != effects.get(id)) throw new IllegalStateException("Could not restore " + id);
        }
        player.performCommand("killeffect");
        getServer().getPluginManager().callEvent(new InventoryClickEvent(player.getOpenInventory(),
                InventoryType.SlotType.CONTAINER, 8, ClickType.LEFT, InventoryAction.PICKUP_ALL));
        reload.invoke(null, player.getUniqueId());
        if (selected.invoke(user) != null) throw new IllegalStateException("Could not cancel");
        if (InventoryClickEvent.getHandlerList().getRegisteredListeners().length != listeners)
            throw new IllegalStateException("Menu listener leak");
    }
    private void reviewed(Player victim, Player killer, java.util.function.Consumer<String> play) {
        boolean first = excluded.equals("Test4");
        var floor = victim.getLocation();
        if (!first) victim.teleport(floor.clone().add(0, 1.25, 0));
        killer.teleport(floor.clone().add(first ? -3 : 4, 0, first ? -4 : -3));
        // Tasks due in the same tick have no guaranteed order. Delimit frames only after
        // R3 finishes its entire scheduler heartbeat, before the next frame can start.
        new org.bukkit.scheduler.BukkitRunnable() {
            int tick = 1;
            public void run() {
                net.minecraft.server.v1_8_R3.MinecraftServer.getServer().processQueue.add(() -> {
                    report("FRAME_" + ++tick);
                    if (first && tick == 25) departed = killer.getName();
                    if (tick == 60) departed = null;
                    if (tick == 82) cancel();
                });
            }
        }.runTaskTimer(this, 1L, 1L);
        for (String id : REVIEWED) play.accept(id);
        report("FRAME_1");
        killer.teleport(floor.clone().add(1, 0, -1)); // In-flight effects must retain the original axis.
        if (!first) victim.teleport(floor);
    }
    private void drops(Player player, int tick) {
        getServer().getScheduler().runTaskLater(this, () -> {
            var items = player.getWorld().getEntitiesByClass(org.bukkit.entity.Item.class);
            long count = items.stream().filter(item -> switch (item.getItemStack().getType()) {
                case MUSHROOM_SOUP, RED_ROSE, DIAMOND -> true;
                default -> false;
            }).count();
            report("DROPS_" + tick + "_" + count);
        }, tick);
    }
    public boolean onCommand(CommandSender sender, Command cmd, String label, String[] args) {
        excluded = args[0];
        Player victim = getServer().getPlayerExact(excluded.equals("Test47") ? "Test5" : "Test47");
        try {
            var plugin = getServer().getPluginManager().getPlugin("aKilleffect");
            var user = plugin.getClass().getClassLoader().loadClass("com.aynclub.akilleffect.utils.User");
            var instance = user.getMethod("getUser", java.util.UUID.class).invoke(null, victim.getUniqueId());
            var effects = (java.util.Map<?, ?>) plugin.getClass().getMethod("getEffectKill").invoke(plugin);
            if (effects.size() != 44) throw new IllegalStateException("Unexpected effects: " + effects.keySet());
            if (excluded.equals("Test4") && args.length == 1) checkMenu(victim, instance, effects);
            Player killer = getServer().getPlayerExact(excluded.equals("Test4") ? "Test5" : "Test4");
            var attacker = user.getMethod("getUser", java.util.UUID.class).invoke(null, killer.getUniqueId());
            var choose = user.getMethod("setEffectKill", user.getMethod("getEffectKill").getReturnType());
            var target = ((org.bukkit.craftbukkit.v1_8_R3.entity.CraftPlayer) victim).getHandle();
            java.util.function.Consumer<String> play = key -> {
                var previous = target.killer;
                try {
                    choose.invoke(attacker, effects.get(key));
                    target.killer = ((org.bukkit.craftbukkit.v1_8_R3.entity.CraftPlayer) killer).getHandle();
                    getServer().getPluginManager().callEvent(new org.bukkit.event.entity.PlayerDeathEvent(
                            victim, new java.util.ArrayList<>(), 0, null));
                } catch (ReflectiveOperationException ex) {
                    throw new IllegalStateException(key, ex);
                } finally {
                    target.killer = previous;
                }
            };
            report("BEGIN_EFFECT_TEST");
            if (args.length > 1) {
                reviewed(victim, killer, play);
            } else if (excluded.equals("other")) {
                for (String key : new String[]{"dropsoup", "dropflowers", "dropdiamond", "heart", "wave",
                        "frostflame", "tnt", "tntbreak", "woolbreak", "redstone", "firework", "rainbow",
                        "spiral", "tornado", "snowfall", "thunder", "music", "firetrail"}) {
                    play.accept(key);
                }
                getServer().getScheduler().runTaskLater(this, () -> {
                    play.accept("dropsoup");
                    play.accept("dropflowers");
                    play.accept("dropdiamond");
                }, 12L);
                drops(victim, 15);
                drops(victim, 55);
                drops(victim, 65);
            } else {
                for (String key : new String[]{"lightning", "enderdragon", "squid", "satan", "meteorite", "black2"}) {
                    play.accept(key);
                }
            }
            getServer().getScheduler().runTaskLater(this, () -> report("END_EFFECT_TEST"), 110L);
            return true;
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException(ex);
        }
    }
}
"""


def collect(client):
    start = len(client.events)
    client.wait_for(set(), lambda: len(client.events) > start and client.events[-1][0] == 2 and b'END_EFFECT_TEST' in client.events[-1][1])
    first = next(i for i, (key, data) in enumerate(client.events[start:], start)
                 if key == 2 and b'BEGIN_EFFECT_TEST' in data)
    return client.events[first+1:]


def particle(buf, protocol):
    if protocol == 47:
        kind, _ = struct.unpack('>i?', buf.read(5))
    else:
        kind = smoke.text(buf)
    return kind, struct.unpack('>7fi', buf.read(32))


def other(client):
    """Exercise the remaining 18 effects, repeating all three drops 12 ticks apart."""
    kinds, blocks = Counter(), Counter()
    notes, drops, flames, colors = [], [], [], Counter()
    lightning = 0
    for key, data in collect(client):
        buf = io.BytesIO(data)
        if key == 42:
            kind, values = particle(buf, client.protocol)
            kinds[kind] += 1
            if kind in (23, 'note'):
                notes.append(values[3:])
            elif kind in (26, 'flame'):
                flames.append(values[1])
            elif kind in (37, 38):
                block = smoke.number(buf)
                assert block & 4095 == 35
                assert values[-1] == (6 if kind == 37 else 3)
                if kind == 38:
                    colors[block >> 12] += 1
        elif key == 2 and b'DROPS_' in data:
            drops.append(smoke.text(buf).split('DROPS_')[1].split('"')[0])
        elif key == 40 and client.protocol == 47 and data[:4] == struct.pack('>i', 2001):
            blocks[int.from_bytes(data[-5:-1], 'big')] += 1
        elif key == 44:
            lightning += 1
    assert drops == ['15_180', '55_90', '65_0'], drops
    assert notes == [(n / 8, 0, 0, 1, 0) for n in range(4)], notes
    assert lightning == 1
    # The last five flames must converge at +2.898, never jump by another three blocks.
    assert len(flames) == 394 and math.isclose(max(flames) - min(flames), 2.829, abs_tol=0.001)
    assert flames.count(max(flames)) == 5
    if client.protocol == 47:
        assert blocks == {46: 12, 152: 8}, blocks
        assert colors == {color: 12 for color in (14, 1, 4, 5, 11, 10, 2)}, colors
        assert kinds == {32: 16800 + 989, 29: 9800 + 60, 18: 989, 26: 394, 10: 216, 30: 120,
                         3: 96, 38: 84, 22: 80, 37: 42, 12: 32, 34: 10, 23: 4, 1: 2, 2: 1}, kinds
    else:
        assert sum(n for kind, n in kinds.items() if kind.startswith('blockcrack_35_')) == 42
        assert sum(n for kind, n in kinds.items() if kind.startswith('blockdust_35_')) == 84
    return f'PASS protocol {client.protocol} | 18 effects, two waves of drops, {sum(kinds.values())} particle packets'


def check(client, excluded):
    """Check client-visible entities, motion, equipment and cleanup after Via conversion."""
    modern = client.protocol == 47

    def entity_id(buf):
        return smoke.number(buf) if modern else struct.unpack('>i', buf.read(4))[0]

    mobs, removed, helmets, heights, explosions, smoke_points = {}, [], [], [], [], []
    kinds = Counter()
    lightning = 0
    fireball = None
    velocity = None
    stand = 30 if modern else 54
    victim = b'Test5' if excluded == 47 else b'Test47'
    for key, data in collect(client):
        buf = io.BytesIO(data)
        if key == 15:
            entity, kind = smoke.number(buf), buf.read(1)[0]
            if kind not in (63, 94, stand):
                continue
            assert kind not in mobs
            mobs[kind] = entity
            x, y, z = struct.unpack('>iii', buf.read(12))
            if kind == 63:
                assert b'\x66\x00\x00\x00\x00' in data  # zero health triggers native dragon death
            elif kind == 94:
                squid_y = y
            else:
                origin = (x / 32, y / 32, z / 32)
                assert b'\x00\x20' in data and victim + b' Fall asleep! :)' in data
                if modern:
                    assert b'\x03\x01\x0a\x0a' in data
        elif key == 4:
            entity = entity_id(buf)
            if buf.read(7) == struct.pack('>hhbh', 4, 397, 1, 3):
                nbt = buf.read() if modern else gzip.decompress(buf.read()[2:])
                assert b'SkullOwner' in nbt and victim in nbt
                helmets.append(entity)
        elif key == 14:
            entity = smoke.number(buf)
            if buf.read(1) == b'\x3f':
                fireball = entity
                x, y, z, owner, ax, ay, az = struct.unpack('>iii2xihhh', buf.read())
                start = (x / 32, y / 32, z / 32)
                assert owner > 0 and ax == 0 and ay < 0 < az
        elif key == 18 and entity_id(buf) == fireball:
            velocity = struct.unpack('>hhh', buf.read())
        elif key == 24 and entity_id(buf) == mobs.get(94):
            heights.append(struct.unpack('>iii', buf.read(12))[1])
        elif key == 19:
            for _ in range(smoke.number(buf) if modern else buf.read(1)[0]):
                removed.append(entity_id(buf))
        elif key == 42:
            kind, values = particle(buf, client.protocol)
            kinds[kind] += 1
            if kind in (12, 'largesmoke'):
                smoke_points.append(values)
            elif kind in (2, 'hugeexplosion'):
                explosions.append(values[:3])
        elif key == 44:
            lightning += 1

    if client.protocol == excluded:
        assert not (mobs or helmets or fireball or lightning or kinds)
        return f'PASS protocol {excluded} | outside the match'
    assert lightning == 1 and set(mobs) == {63, 94, stand} and helmets == [mobs[stand]]
    assert fireball and velocity and len(set(mobs.values()) | {fireball}) == 4
    assert all(removed.count(entity) == 1 for entity in [*mobs.values(), fireball])
    assert heights == [squid_y + i * 16 for i in range(1, 21)], heights
    x, y, z = origin
    assert start == (x, y + 11, z - 9)
    # Integrate the actual fixed-point vectors using the client's air drag and acceleration.
    length = math.hypot(ay, az)
    for pos, speed, accel, target in zip(start, velocity, (ax, ay, az), origin):
        v = speed / 8000
        for _ in range(16):
            pos += v
            v = (v + accel * 0.1 / length) * 0.95
        assert abs(pos - target) < 0.04, (pos, target)
    assert len(explosions) == 4 and explosions[1] == origin
    assert math.dist(explosions[2], (x, y + 9.2, z)) < 0.01
    assert len(smoke_points) == 831
    for px, py, pz, *_, count in smoke_points[:30]:
        assert count == 1 and py == y and abs(math.hypot(px - x, pz - z) - 4) < 0.001
    assert smoke_points[30][:3] == (x, y + 2, z) and smoke_points[30][-1] == 30
    assert kinds == ({12: 831, 26: 220, 19: 100, 2: 4} if modern else
                     {'largesmoke': 831, 'flame': 220, 'dripLava': 100, 'hugeexplosion': 4}), kinds
    return f'PASS protocol {client.protocol} | 4 restored effects, lightning, dragon, cleanup'


def reviewed(client, excluded):
    """Verify the 20 additions against actual client packets, including a mid-animation departure."""
    tick, packets = 0, []
    modern = client.protocol == 47
    particle_names = {3: 'fireworksSpark', 6: 'wake', 11: 'smoke', 24: 'portal', 25: 'enchantmenttable',
                      26: 'flame', 29: 'cloud', 30: 'reddust', 34: 'heart'}
    for key, data in collect(client):
        buf = io.BytesIO(data)
        if key == 2 and b'FRAME_' in data:
            tick = int(smoke.text(buf).split('FRAME_')[1].split('"')[0])
        if key != 42:
            continue
        kind, values = particle(buf, client.protocol)
        if modern:
            if kind == 36:
                item, damage = smoke.number(buf), smoke.number(buf)
                # ViaRewind renders block items as block fragments on 1.7.
                kind = ('blockcrack' if item < 256 else 'iconcrack') + f'_{item}_{damage}'
            elif kind == 38:
                block = smoke.number(buf)
                kind = f'blockdust_{block & 4095}_{block >> 12}'
            else:
                kind = particle_names[kind]
        assert not buf.read()
        packets.append((tick, kind, values))

    assert tick == 82
    if client.protocol == excluded:
        assert not packets
        return f'PASS protocol {excluded} | 20 additions hidden outside match'
    limit = 25 if excluded == 4 and client.protocol == 5 else 80
    assert max(t for t, _, _ in packets) == limit - 1
    x, y, z = next(v[:3] for _, kind, v in packets if kind == 'portal')
    y -= 1
    fx, fz = (0.6, 0.8) if excluded == 4 else (-0.8, 0.6)
    flames = defaultdict(list)
    dust, pulses, sparks, batches, loot = Counter(), Counter(), Counter(), Counter(), Counter()
    for t, kind, (px, py, pz, a, b, c, speed, count) in packets:
        dx, dy, dz = px - x, py - y, pz - z
        if kind == 'flame':
            if dy > 3.05:
                assert abs(math.hypot(dx, dy - 3.5, dz) - 0.42) < 0.001
                pulses[t, 'ball'] += 1
            else:
                # Projection along the original attack, even after the killer teleports.
                flames[t].append(dx * fx + dz * fz)
        elif kind == 'reddust':
            assert count == 0 and speed == 1
            color = (round(a * 255) << 16) | (round(b * 255) << 8) | round(c * 255)
            dust[t, color] += 1
            if color in (0xf21d28, 0xffcb42):
                jump = 0 if excluded == 4 else 1.25
                assert abs(dy + jump - 0.1) < 0.001 and math.hypot(dx, dz) <= 2.481
        elif kind == 'wake' and count == 1:
            pulses[t, 'rung'] += 1
        elif kind in ('cloud', 'smoke') and abs(dy) < 0.001:
            assert count == 100
            pulses[t, kind] += 1
        elif kind == 'fireworksSpark':
            assert abs(math.hypot(dx, dz) - 1) < 0.001 and abs(dy - 0.8) < 0.001
            sparks[t] += 1
        elif count == 0:
            assert t == 0 and speed == 1 and b > 0
            loot[kind] += 1
        elif t == 18:
            assert kind == 'iconcrack_331_0' and count == 28 and abs(dy - 2.85) < 0.001
            pulses[t, 'bloom'] += 1
        else:
            assert t == 0 and abs(dy - 1) < 0.001
            batches[kind, count] += 1

    expected = Counter({('enchantmenttable', 500): 1, ('portal', 50): 1, ('wake', 100): 2,
                        ('cloud', 100): 1, ('cloud', 30): 1, ('iconcrack_331_0', 280): 1,
                        ('blockdust_152_0', 280): 1, ('heart', 10): 1})
    for block in ('121_0', '95_3', '95_11', '79_0', '80_0', '35_14', '86_0', '32_0', '160_14', '35_14'):
        expected['blockcrack_' + block, 50] += 1
    for item in (296, 260):
        expected[f'iconcrack_{item}_0', 50] += 1
    for color in (14, 1, 4, 5, 3, 11, 10):
        expected[f'blockcrack_35_{color}', 20] += 1
    for fish in range(4):
        expected[f'iconcrack_349_{fish}', 20] += 1
    assert batches == expected, (batches - expected, expected - batches)
    assert loot == {f'iconcrack_{item}_0': 12 for item in (264, 266, 265, 388)}
    assert sparks == {4: 24}
    expected_dust, expected_pulses = Counter(), Counter()
    for t in range(limit):
        distances = []
        if t < 12:
            for j in (2*t, 2*t + 1):
                distances.extend([j * 3.4 / 23] * 8)
        for j in range(3*t, 3*t + 3):
            distances.extend([(j % 76) * 0.2] * 2)
            distances.extend([j * 0.05] * 4)
            if j % 76 % 10 == 0:
                expected_pulses[t, 'rung'] += 15
                expected_dust[t, 0xef2328] += 15
        assert len(flames[t]) == len(distances), (t, flames[t])
        for actual, target in zip(sorted(flames[t]), sorted(distances)):
            assert abs(actual - target) < 0.001, (t, actual, target)
        if t < 4 or 8 <= t < 68:
            expected_dust[t, 0xf21d28] = 15
        if 4 <= t < 68:
            expected_dust[t, 0xffcb42] = 10
        if t < 72 and t % 3 == 0:
            expected_dust[t, 0xec1424] = 64
        if t < 18:
            expected_dust[t, 0xaf1025] = expected_dust[t, 0xfa3b35] = 3
        if t % 7 == 0:
            for color in (0xff6345, 0xffd747, 0x77ffba, 0x5adbff, 0xa08bff):
                expected_dust[t, color] = 15
            expected_pulses[t, 'ball'] = 18
        if t in (0, 2, 4, 6, 8):
            expected_pulses[t, 'cloud'] = expected_pulses[t, 'smoke'] = 1
    expected_pulses[18, 'bloom'] = 1
    expected_dust[4, 0xffd65a] = 24
    for actual, target in ((dust, expected_dust), (pulses, expected_pulses)):
        assert actual == target, ((actual - target).most_common(5), (target - actual).most_common(5))
    return f'PASS protocol {client.protocol} | 20 additions, {limit} ticks, {len(packets)} packets'


def run(args, tmp):
    class Watch(smoke.Client):
        def __init__(self, port, protocol):
            self.events = []
            super().__init__(port, 2, protocol)

        def receive(self):
            key, pkt = super().receive()
            if key in (2, 4, 14, 15, 18, 19, 24, 40, 42, 44):
                self.events.append((key, pkt.getvalue()[pkt.tell():]))
            return key, pkt

    path = tmp/'TestMatch.java'
    path.write_text(FIXTURE, encoding='utf8')
    subprocess.run([Path(os.environ['JAVA_HOME'])/'bin/javac', '--release', '17', '-proc:none', '-encoding', 'UTF-8',
                    '-cp', args.jar, path], check=True)
    with zipfile.ZipFile(tmp/'Fixture.jar', 'w') as jar:
        for file in tmp.glob('TestMatch*.class'):
            jar.write(file, file.name)
        jar.writestr('plugin.yml', 'name: MicetPvP\nmain: TestMatch\nversion: 1\ncommands:\n  effectcheck: {}\n')
    args.plugin.append(tmp/'Fixture.jar')
    out = Path('target/r3-smoke').resolve()
    out.mkdir(parents=True, exist_ok=True)
    with smoke.backend(args, out) as (_, port, lines, command, _):
        clients = []
        try:
            for protocol in (4, 5, 47):
                if clients:
                    time.sleep(4.3)
                c = Watch(port, protocol)
                clients.append(c)
                c.send(0, smoke.string('Test'+str(protocol)))
                k, pkt = c.receive()
                if k == 3:
                    c.compression = smoke.number(pkt)
                    k, pkt = c.receive()
                assert k == 2, pkt.read()
                c.wait_for({1, 8, 'chunk'})
                c.start_movement()
            for excluded in (4, 47):
                command(f'effectcheck Test{excluded} reviewed')
                with ThreadPoolExecutor(max_workers=3) as pool:
                    jobs = [pool.submit(reviewed, c, excluded) for c in clients]
                    for job in jobs:
                        print(job.result())
            for excluded in (4, 5, 47, None):
                command('effectcheck '+('Test'+str(excluded) if excluded else 'other'))
                with ThreadPoolExecutor(max_workers=3) as pool:
                    jobs = [pool.submit(check, c, excluded) if excluded else pool.submit(other, c) for c in clients]
                    for job in jobs:
                        print(job.result())
        finally:
            for c in clients:
                c.close()
    print('PASS all 44 menu selections, persistence readback, cancel, and death events')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--core', required=True, type=Path)
    cli.add_argument('--eula-agreed', action='store_true', required=True)
    args = cli.parse_args()
    sys.path.insert(0, str(args.core.resolve()/'tools/r3'))
    import smoke
    args.jar = smoke.JAR
    args.audit = args.velocity = args.no_compression = False
    args.plugin = [smoke.ROOT/'reference-1.8/plugins'/name for name in
                   ('ViaVersion-5.13.2.jar', 'ViaBackwards-5.13.2.jar', 'ViaRewind-4.2.1.jar')]
    from packet_stack import PROVIDER, TARGET, verify
    verify()
    args.plugin.append(TARGET/PROVIDER)
    args.plugin.append(Path('target/aKilleffect-1.0-SNAPSHOT.jar'))
    with tempfile.TemporaryDirectory() as tmp:
        run(args, Path(tmp))
