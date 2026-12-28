fork of aKilleffect "is a killeffect plugin of AynClub."

## MicetSpigot 1.8.8

使用 Java 17。先构建 [MicetSpigot 的 port/1.8 分支](https://github.com/BestBcz/MicetSpigot/tree/port/1.8)。在核心目录按联调文档运行 `python tools/r3/packet_stack.py` 构建配套的外置 PE 与 Grim Lite，然后运行 `python tools/r3/install-plugin-deps.py` 安装编译依赖，再在本目录执行 `mvn clean package`。

服务器加载外置 PacketEvents。闪电与末影龙只向对局观众发送，各客户端使用独立的数据包。ViaRewind 在后端转换 1.7 客户端的协议。


鸣谢开源项目：https://github.com/Marcraft9/AKE

### 联调

核心仓库准备好 2B 版本的 Via 与 PacketEvents 后，在同意 Minecraft EULA 的本机测试环境运行 `python tools/r3-effects.py --core ../MicetSpigot --eula-agreed`，按实际工作树位置调整路径。脚本在独立测试服临时模拟 MicetPvP 对局成员查询，核对三个协议收到的闪电、末影龙零血元数据、粒子和销毁包，轮换验证对局外玩家收不到特效。
