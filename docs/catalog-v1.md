# 公共 HTTPS 扩展目录（v0.1.0）

客户端复用玩家选定的 HTTPS 区服地址（校验证书与主机名），依次发起两次无认证公开 `GET` 请求，不携带 `Authorization`、`Cookie` 或 `Origin` 头。响应均为无 BOM 的 UTF-8 JSON。完整定义见 [OpenAPI](../v1/openapi.json)。

## 请求流程

| 顺序 | 路径 | 大小上限 | 说明 |
| --- | --- | ---: | --- |
| 1 | `GET /of-contracts/v1/realm` | 16,384 B | 校验协议标识、版本、`content.catalog.v1` 能力，读取 `content_manifest` |
| 2 | `GET /of-contracts/v1/content` | 65,536 B | 先校验响应原始字节的 SHA-256 等于 `content_manifest`，再解析 JSON |

- **`realm` 必填固定值**：`contract_id = "ofsf.extensions.v1"`，`contract_version = "0.1.0"`，`baseline = "ofsf.native"`，`client_profile = "ofsf.pc.native.v1"`，`capabilities` 包含 `"content.catalog.v1"`。
- **并发更新重试**：若两次读取间恰逢服主更新目录导致 SHA-256 不一致，从第 1 步重试一次；仍不一致或报错则跳过本次扩展加载，不影响原生进图。

## 条目约束

- `items` 最多 **128** 项，`id` 全局唯一；禁止重复 JSON 键、未知字段或未知 `kind`。
- `id` 与 `minigame.entry`：3–96 字符，点分隔至少两段，每段匹配 `[a-z][a-z0-9-]*`。
- `guide`：含 `id, kind, title, text`；`minigame`：含 `id, kind, title, entry`（指向客户端本地已注册的模块动作，不下载远程代码）。
- `title`：1–80 个码点，首尾无空白；`text`：1–2,048 个码点，至少含一个非空白字符，允许 `\n` 换行，禁止控制字符与代理项。
- 未发布目录时返回 HTTP 200 与空数组 `items: []`；目录文件损坏时返回 HTTP 503 `{"error":"content_catalog_unavailable"}`。

## 标准测试向量

| 样本 | `content.json` 字节数 | SHA-256（`content_manifest`） |
| --- | ---: | --- |
| [空目录](../tests/vectors/empty/content.json) | 39 | `966bda111ed8bf464ddf84ffcab37106574b121fa69237ac2741517b0840e1bf` |
| [三项中文示例](../tests/vectors/sample/content.json) | 392 | `71d7899558cdc9e893f355b532065567f62fa5f8339ee29521f3b78b0d868009` |
