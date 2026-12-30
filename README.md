fork of aKilleffect "is a killeffect plugin of AynClub."

## MicetSpigot 1.8.8

只需拉取本仓库的 `main`，使用 JDK 17 和 Maven 3.9 执行 `mvn clean package`。Maven 会从 [Micet-PotPvP 的 lib 分支](https://github.com/BestBcz/Micet-PotPvP/tree/lib) 的固定提交下载缺少的 MicetSpigot 和 PacketEvents。首次构建请关闭离线模式。

服务器加载外置 PacketEvents，ViaRewind 在后端转换 1.7 客户端的协议。执行 `/killeffect` 打开六行菜单，共 **44 项**，默认雷击。原有 24 项的位置和存档 ID 不变，末尾新增 20 项，无需安装 DeathEffects 或 EffectLib。

下载或在本机打开[插件离线预览](tools/killeffect-preview.html)，选“新增”逐项查看这 20 项。彩虹与彩虹爆裂各占一项，血色螺旋、血色绽放、冰焰各占一项，可独立选择、审核和备注。另见[存档 ID 与实机检查点](docs/击杀特效清单.md)。

在 MicetPvP 中，新增 20 项和雷击、雷暴、末影龙陨落、鱿鱼升空、撒旦、陨石、浓烟环只发给同局同世界的玩家和观众。其他 17 项保持原有的世界范围行为。

另有独立的 [DeathEffects 候选特效审核页](tools/deatheffects-preview.html)，按[上游源码](https://github.com/ShivaTeam/WiharLegacy2024/tree/1f4536f2c08a75941294af2d41787751ac81a3da/DeathEffects)模拟 53 项特效。可切换改良设想或本地对照，逐项记录决定与备注，导出 Markdown 后可从「预览说明」导入续审。审核结果只保存在浏览器和导出的文件中，不会改动服务器菜单。

鸣谢开源项目：https://github.com/Marcraft9/AKE

### 联调

核心仓库准备好 2B 版本的 Via 与 PacketEvents 后，在同意 Minecraft EULA 的本机测试环境运行 `python tools/r3-effects.py --core ../MicetSpigot --eula-agreed`，按实际工作树位置调整路径。脚本在本仓库的 `target/r3-smoke` 创建独立测试服，模拟 MicetPvP 对局成员查询，用 Bukkit 死亡事件触发特效。测试涵盖 44 项菜单选择和读回、协议 4 / 5 / 47 的数据包、攻击方向、空中击杀、粒子时序、连杀清理和对局隔离。客户端画面和实际皮肤仍需实机复核。
