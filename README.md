# OF Contracts · 开放空间统一协议

`OF_SF`（服务端）、`OF_SF_Launcher`（登陆器）与 `overfiled-mod`（客户端扩展）共用的跨实现协议标准。当前发布版本：**0.1.0**。

## 协议组成

| 模块 | 规范与定义 | 用途 |
| --- | --- | --- |
| 扩展内容目录 | [HTTPS 接口说明](docs/catalog-v1.md) · [OpenAPI](v1/openapi.json) · [区服 Schema](v1/realm.schema.json) · [目录 Schema](v1/catalog.schema.json) | 登陆器与 Mod 探测区服能力，拉取图文指南与本地小游戏入口 |
| 原生 PC 协议档案 | [档案说明](v1/native/README.md) · [消息表](v1/native/messages.csv) · [Protobuf](v1/native/net.proto) · [构建指纹](v1/native/native-profile.json) | 核对 1.1.12 客户端 303 对请求/响应与 127 条通知的编号及字段 |
| 跨节点场景互联 | [OF-SF/WORLD/1 规范](docs/scene-peer-v1.md) | 多个区服节点通过双向 TLS 同步同一公共场景/频道内的玩家视野 |
| 对接示例与测试向量 | [可编辑示例](examples/catalog.json) · [固定响应样本](tests/vectors) | 离线校验证书无关的字节摘要、Schema 与异常边界 |

## 离线校验

需 Python 3.11+：

```sh
python -m pip install -r requirements.txt
python tools/check.py
python tools/check_native.py
```

校验第三方实现的实际响应时，将 `/of-contracts/v1/realm` 与 `/of-contracts/v1/content` 的原始响应字节保存后执行：

```sh
python tools/check.py --pair realm.json content.json
```

## 演进原则

1. 修改目录字段或能力标识时，同步更新 `v1/openapi.json`、两份 JSON Schema 及 `tests/vectors`（`content_manifest` 按原始传输字节计算 SHA-256）。
2. 修改原生协议映射时，在 `v1/native/` 同步登记客户端版本、消息表与字段定义。
3. 扩展目录仅提供公开只读内容；背包、货币与存档始终由所属区服服务端裁决。不兼容变更须递增版本号或新增能力名。

许可：仓库采用 [GPL-3.0](LICENSE)；`v1/native/` 中的消息表与 `net.proto` 源自 `byzp/of-ps`，遵循 [AGPL-3.0](v1/native/COPYING)。
