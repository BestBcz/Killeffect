fork of aKilleffect "is a killeffect plugin of AynClub."

## MicetSpigot 1.8.8

只需拉取本仓库的 `main`，使用 JDK 17 和 Maven 3.9 执行 `mvn clean package`。Maven 会从 [Micet-PotPvP 的 lib 分支](https://github.com/BestBcz/Micet-PotPvP/tree/lib) 的固定提交下载缺少的 MicetSpigot 和 PacketEvents。首次构建请关闭离线模式。

服务器加载外置 PacketEvents，ViaRewind 在后端转换 1.7 客户端的协议。菜单共 24 项，默认雷击。鱿鱼升空、撒旦、陨石和浓烟环沿用旧存档 ID，排在原有选项后面。与雷击、雷暴和末影龙一样，这四项在 MicetPvP 中只发给同局玩家和观众。

下载或在本机打开 [离线预览](tools/killeffect-preview.html)，选择“本次恢复”即可切换修复版与历史版。另见[版本清单与实机检查点](docs/击杀特效清单.md)。


鸣谢开源项目：https://github.com/Marcraft9/AKE

### 联调

核心仓库准备好 2B 版本的 Via 与 PacketEvents 后，在同意 Minecraft EULA 的本机测试环境运行 `python tools/r3-effects.py --core ../MicetSpigot --eula-agreed`，按实际工作树位置调整路径。脚本在本仓库的 `target/r3-smoke` 创建独立测试服，模拟 MicetPvP 对局成员查询。测试涵盖 24 项特效、菜单选择、协议 4 / 5 / 47 的数据包、连杀清理及恢复项的对局隔离。客户端画面和实际皮肤仍需实机复核。
