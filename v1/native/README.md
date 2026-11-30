# 原生 PC 协议档案（`ofsf.pc.native.v1`）

本目录记录《开放空间》1.1.12 PC 客户端与服务端通信所使用的原生报文编号与 Protobuf 定义：

- [messages.csv](messages.csv)：无表头 UTF-8（LF）编号表，按 ID 升序收录 **733** 条消息（303 请求、303 响应、127 通知）。
- [net.proto](net.proto)：对应消息结构的 Protobuf 定义（LF）。
- [native-profile.json](native-profile.json)：客户端构建指纹、PacketHead 封装格式及上述文件的 SHA-256 校验值。

## 校验方法

离线检查注册表唯一性、排序与文件摘要：

```sh
python tools/check_native.py
```

在 `OF_SF` 仓库针对本地已安装客户端核对消息表（支持 `taptap`、`bili`、`steam`、`old`）：

```sh
python tools/verify_native_contract.py --client taptap "<客户端目录>" --export-registry out.csv
```

## 来源与许可

- `native-profile.json` 源自 `OF_SF`，遵循 [GPL-3.0](../../LICENSE)。
- `messages.csv` 与 `net.proto` 源自 [byzp/of-ps](https://github.com/byzp/of-ps)，遵循 [AGPL-3.0](COPYING)。
