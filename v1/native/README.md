# 原生 PC 协议档案

档案 `ofsf.pc.native.v1` 用于原版客户端和区服处理器。按消息名在 [messages.csv](messages.csv) 找编号，再在 [net.proto](net.proto) 查 Protobuf 字段。[native-profile.json](native-profile.json) 保存构建指纹、报文封装、摘要及部分请求的回包与回归用例。档案中的源码和测试路径相对于固定版本的 [OF_SF 根目录](https://github.com/YCLiuge/OF_SF/tree/af82cad4e56c4e57ad9f26d39f019ffa149708d7)。

## 复验

在本标准仓库根目录运行 `python tools/check_native.py`。Python 3.11+ 即可离线检查注册表的顺序、唯一性、消息声明、数量和两份文件的 SHA-256。CSV 按编号升序，没有表头，使用 UTF-8 和 LF，含末尾换行。`net.proto` 以 LF 保存。

需要核对零售版或更新快照时，在上面固定的 OF_SF 检出中运行下列命令，安装 Python 依赖 `protobuf` 后可直接执行。

```text
python tools/verify_native_contract.py --client taptap <客户端目录> --export-registry <输出文件>
```

可选渠道名为 `taptap`、`bili`、`steam`、`old`。前三份已核对 303 种请求、303 种响应、127 种通知的编号及全部请求与响应的顶层字段名和编号。开服版只核对构建与元数据指纹。各渠道的登录和游戏内表现需另外实测。使用 `--lolo <Lolo目录>` 可核对固定版本的消息编号和多人房间事件枚举。[原生档案校验工具](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/tools/verify_native_contract.py) · [Lolo 基线](https://github.com/BanterSR/Lolo/tree/375423e8c0806bfe8804001ac46d8bc371843045)

## 来源与许可

- `native-profile.json` 来自 OF_SF，遵循其 [GPL-3.0 许可](../../LICENSE)。档案中的 `reference_revision` 表示原生协议比对基线。[原始档案](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/contracts/v1/native-profile.json)
- `messages.csv` 由 OF_SF 的 `MsgId` 导出。`net.proto` 来自同一版本的上游协议目录，统一使用 LF。两份文件均沿用 byzp/of-ps 上游的 [AGPL-3.0 许可](COPYING)。[注册表](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/app/upstream/network/msg_id.py) · [Protobuf 定义](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/app/upstream/proto/net.proto) · [of-ps 基线](https://github.com/byzp/of-ps/tree/fa2142b8521e802beb23fc6ed538205b9f4f1513)
