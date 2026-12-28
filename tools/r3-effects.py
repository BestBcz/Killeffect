"""Run from a built Killeffect worktree. Compile a test-only match provider in a temporary folder."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import io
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

public final class TestMatch extends JavaPlugin {
    private String excluded;
    public TestMatch getMatchHandler() { return this; }
    public Object getMatchPlayingOrSpectating(Player player) {
        return player.getName().equals(excluded) ? null : this;
    }
    public boolean onCommand(CommandSender sender, Command cmd, String label, String[] args) {
        excluded = args[0];
        Player victim = getServer().getPlayerExact("Test47");
        try {
            var plugin = getServer().getPluginManager().getPlugin("aKilleffect");
            var user = plugin.getClass().getClassLoader().loadClass("com.aynclub.akilleffect.utils.User");
            var instance = user.getMethod("getUser", java.util.UUID.class).invoke(null, victim.getUniqueId());
            var effects = (java.util.Map<?, ?>) plugin.getClass().getMethod("getEffectKill").invoke(plugin);
            for (String key : new String[]{"lightning", "enderdragon"}) {
                Object effect = effects.get(key);
                effect.getClass().getMethod("update", user).invoke(effect, instance);
            }
            getServer().getScheduler().runTaskLater(this, () -> {
                for (Player p : getServer().getOnlinePlayers()) p.sendMessage("END_EFFECT_TEST");
            }, 110L);
            return true;
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException(ex);
        }
    }
}
"""


def check(client, excluded):
    start = len(client.events)
    client.wait_for(set(), lambda: len(client.events) > start and client.events[-1][0] == 2 and b'END_EFFECT_TEST' in client.events[-1][1])
    packets = client.events[start:]
    dragons = []
    removed = []
    for key, data in packets:
        buf = io.BytesIO(data)
        if key == 15:
            entity = smoke.number(buf)
            if buf.read(1) == b'\x3f':
                dragons.append(entity)
                # Index 6, metadata type float, health zero on the wire.
                assert b'\x66\x00\x00\x00\x00' in data
        elif key == 19:
            if client.protocol == 47:
                for _ in range(smoke.number(buf)):
                    removed.append(smoke.number(buf))
            else:
                for _ in range(buf.read(1)[0]):
                    removed.append(struct.unpack('>i', buf.read(4))[0])
    lightning = sum(k == 44 for k, _ in packets)
    particles = sum(k == 42 for k, _ in packets)
    print('protocol', client.protocol, 'excluded', excluded, 'lightning', lightning,
          'dragons', dragons, 'particles', particles, 'removed', removed)
    expected = int(client.protocol != excluded)
    assert lightning == len(dragons) == expected
    assert all(removed.count(entity) == 1 for entity in dragons)
    assert particles == 2 * expected


def run(args, tmp):
    class Watch(smoke.Client):
        def __init__(self, port, protocol):
            self.events = []
            super().__init__(port, 2, protocol)

        def receive(self):
            key, pkt = super().receive()
            if key in (2, 15, 19, 42, 44):
                self.events.append((key, pkt.getvalue()[pkt.tell():]))
            return key, pkt

    path = tmp/'TestMatch.java'
    path.write_text(FIXTURE)
    subprocess.run([Path(os.environ['JAVA_HOME'])/'bin/javac', '--release', '17', '-proc:none',
                    '-cp', args.jar, path], check=True)
    with zipfile.ZipFile(tmp/'Fixture.jar', 'w') as jar:
        jar.write(tmp/'TestMatch.class', 'TestMatch.class')
        jar.writestr('plugin.yml', 'name: MicetPvP\nmain: TestMatch\nversion: 1\ncommands:\n  effectcheck: {}\n')
    args.plugin.append(tmp/'Fixture.jar')
    with smoke.backend(args, smoke.ROOT/'target/r3-smoke') as (_, port, lines, command, _):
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
            for excluded in (4, 5):
                command('effectcheck Test'+str(excluded))
                with ThreadPoolExecutor(max_workers=3) as pool:
                    jobs = [pool.submit(check, c, excluded) for c in clients]
                    for job in jobs:
                        job.result()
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
    (smoke.ROOT/'target/r3-smoke').mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        run(args, Path(tmp))
