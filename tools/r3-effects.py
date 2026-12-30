"""Run from a built Killeffect worktree. Compile a test-only match provider in a temporary folder."""
import argparse
import gzip
from collections import Counter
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
    private String excluded;
    public TestMatch getMatchHandler() { return this; }
    public Object getMatchPlayingOrSpectating(Player player) {
        return player.getName().equals(excluded) ? null : this;
    }
    private void report(String text) {
        for (Player p : getServer().getOnlinePlayers()) p.sendMessage(text);
    }
    private void checkMenu(Player player, Object user, java.util.Map<?, ?> effects) throws ReflectiveOperationException {
        int listeners = InventoryClickEvent.getHandlerList().getRegisteredListeners().length;
        int slot = 29; // Four additions follow the existing twenty, starting at slot 9.
        var selected = user.getClass().getMethod("getEffectKill");
        if (selected.invoke(user) != effects.get("lightning")) throw new IllegalStateException("Changed default");
        for (String id : new String[]{"squid", "satan", "meteorite", "black2"}) {
            player.performCommand("killeffect");
            var click = new InventoryClickEvent(player.getOpenInventory(), InventoryType.SlotType.CONTAINER,
                    slot++, ClickType.LEFT, InventoryAction.PICKUP_ALL);
            getServer().getPluginManager().callEvent(click);
            if (!click.isCancelled() || selected.invoke(user) != effects.get(id))
                throw new IllegalStateException("Could not select " + id);
        }
        if (InventoryClickEvent.getHandlerList().getRegisteredListeners().length != listeners)
            throw new IllegalStateException("Menu listener leak");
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
            if (effects.size() != 24) throw new IllegalStateException("Unexpected effects: " + effects.keySet());
            if (excluded.equals("Test4")) checkMenu(victim, instance, effects);
            var update = user.getClassLoader().loadClass("com.aynclub.akilleffect.effect.MainEffectKill")
                    .getMethod("update", user, user);
            java.util.function.Consumer<String> play = key -> {
                try {
                    update.invoke(effects.get(key), instance, instance);
                } catch (ReflectiveOperationException ex) {
                    throw new IllegalStateException(key, ex);
                }
            };
            report("BEGIN_EFFECT_TEST");
            if (excluded.equals("other")) {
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
    path.write_text(FIXTURE)
    subprocess.run([Path(os.environ['JAVA_HOME'])/'bin/javac', '--release', '17', '-proc:none',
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
            for excluded in (4, 5, 47, None):
                command('effectcheck '+('Test'+str(excluded) if excluded else 'other'))
                with ThreadPoolExecutor(max_workers=3) as pool:
                    jobs = [pool.submit(check, c, excluded) if excluded else pool.submit(other, c) for c in clients]
                    for job in jobs:
                        print(job.result())
        finally:
            for c in clients:
                c.close()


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
