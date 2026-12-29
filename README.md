fork of aKilleffect "is a killeffect plugin of AynClub."

## MicetSpigot 1.8.8

只需拉取本仓库的 `main`，使用 JDK 17 和 Maven 3.9 执行 `mvn clean package`。Maven 会从 [Micet-PotPvP 的 lib 分支](https://github.com/BestBcz/Micet-PotPvP/tree/lib) 的固定提交下载缺少的 MicetSpigot 和 PacketEvents。首次构建请关闭离线模式。

服务器加载外置 PacketEvents。闪电与末影龙只向对局观众发送，各客户端使用独立的数据包。ViaRewind 在后端转换 1.7 客户端的协议。


鸣谢开源项目：https://github.com/Marcraft9/AKE

### 联调

核心仓库准备好 2B 版本的 Via 与 PacketEvents 后，在同意 Minecraft EULA 的本机测试环境运行 `python tools/r3-effects.py --core ../MicetSpigot --eula-agreed`，按实际工作树位置调整路径。脚本在独立测试服临时模拟 MicetPvP 对局成员查询，核对三个协议收到的闪电、末影龙零血元数据、粒子和销毁包，轮换验证对局外玩家收不到特效。
