# 公共 HTTPS 扩展目录 0.1.0

客户端使用玩家选定的同一 HTTPS 区服根地址，校验服务端证书及主机名。两次读取均为无正文的公开 GET，无需账号。请求中省略 Authorization、Cookie 和 Origin。成功响应为无 BOM 的 UTF-8 JSON。OF_SF 返回 `Cache-Control: no-store`。机器定义见 [OpenAPI](../v1/openapi.json)。

| 顺序 | 路径 | 接收上限与用途 |
| --- | --- | --- |
| 1 | `/of-contracts/v1/realm` | 为兼容 r8，正文至多 16,384 字节。确认协议身份、版本、能力和目录摘要。 |
| 2 | `/of-contracts/v1/content` | 正文至多 65,536 字节。先核对 SHA-256，再解析 JSON。 |

`realm` 必须声明 `contract_id=ofsf.extensions.v1`、`contract_version=0.1.0`、`baseline=ofsf.native`、`client_profile=ofsf.pc.native.v1`。`capabilities` 包含 `content.catalog.v1`。`ruleset_revision` 表示区服公布的玩法规则修订，当前参考实现返回 `null`。[区服声明 Schema](../v1/realm.schema.json)

`content_manifest` 是第二个响应正文**原始字节**的 SHA-256，编码为 64 位小写十六进制。空白、键顺序、转义与末尾换行都会影响摘要。两次 GET 之间可能恰遇更新；若摘要不一致，从第一步重新读取一次。第二次仍不一致、版本不匹配或发生读取错误时，客户端停止加载本次扩展目录，原生游戏入口可继续使用。

## 内容与错误

- 两份响应的 `contract_version` 必须相同。发布者输出 `0.1.0`。r8 精确匹配该版本；此次核对的 Mod 读取器接受 `0.1.x`。
- `items` 最多 128 项。`id` 在整个目录中唯一。`id` 与小游戏的 `entry` 均为 3–96 个字符，用点分隔至少两段；每段以小写 ASCII 字母开头，其后可用小写字母、数字及连字符。
- `guide` 使用 `id, kind, title, text`；`minigame` 使用 `id, kind, title, entry`。标题限 1–80 个 Unicode 码点，去除首尾空白后须与原值相同。正文限 1–2,048 个码点，至少有一个非空白字符。两者均排除控制字符和代理码点，正文允许 LF 换行。发布者拒绝额外的目录字段、重复 JSON 键、重复条目 ID 以及未知类型。[目录 Schema](../v1/catalog.schema.json)
- Mod 将 `entry` 解释为本机入口标识。玩家选择后才打开对应小游戏。未知类型或本机没有适配的入口可跳过。服主可以先编辑[三项示例](../examples/catalog.json)，再通过 OF_SF 的目录发布命令生效。
- 尚未发布内容时，OF_SF 返回 HTTP 200 和合法的空 `items`。已发布文件损坏时，两条接口返回 HTTP 503，错误体为 `{"error":"content_catalog_unavailable"}`。旧区服缺少该接口时，扩展功能显示不可用。

## 固定响应

| 样本 | content 字节 | SHA-256 |
| --- | ---: | --- |
| [空目录](../tests/vectors/empty/content.json) | 39 | `966bda111ed8bf464ddf84ffcab37106574b121fa69237ac2741517b0840e1bf` |
| [三项中文目录](../tests/vectors/sample/content.json) | 392 | `71d7899558cdc9e893f355b532065567f62fa5f8339ee29521f3b78b0d868009` |

两组样本由 [OF_SF 发布实现](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/app/of_contracts.py)生成。每组的 `realm.json` 与同目录的 `content.json` 配套。`examples/catalog.json` 为便于编辑的排版版本。
