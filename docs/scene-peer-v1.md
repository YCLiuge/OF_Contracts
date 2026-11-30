# 跨节点场景互联协议 `OF-SF/WORLD/1`

可选集群协议，用于多个独立 `OF_SF` 区服节点同步同一公共场景、同一频道内的在场玩家显示与移动。账号、背包、战斗与存档仍保留在玩家各自登录的节点。

## 1. 拓扑与双向 TLS 握手

- **预共享拓扑**：所有节点配置相同的世界名 `world`、节点表 `nodes`（各节点叶证书 DER SHA-256 指纹及不重叠的原生 UID 闭区间 `1..4294967294`）与场景归属表 `scenes`。
- **`manifest` 摘要**：对 `[world, nodes_map, scenes_map]` 按键名 ASCII 字典序递归排序、紧凑无空白序列化后计算 SHA-256（小写十六进制）。`nodes_map` 值为 `[cert_sha256, min_uid, max_uid]`；`scenes_map` 值为单一节点名或有序节点数组。
- **帧封装**：基于专用 TCP + 双向 TLS 1.2+，4 字节大端长度前缀 + UTF-8 JSON（握手帧 1–512 B，常规帧 1–262,144 B，拒绝重复键与 `NaN`/`Infinity`）。
- **握手**：拨号方发送 `{"wire":"OF-SF/WORLD/1","node":"<本节点>","manifest":"<sha256>"}`，接收方核对证书指纹与 `manifest` 一致后按同格式回复自身节点名。心跳使用 `{"ping":1}` → `{"pong":1}`。

## 2. 频道分片与在场同步 RPC

`scenes` 支持单节点字符串（如 `"1": "east"`）或按频道轮转的节点数组（如 `"9999": ["west", "east"]`，频道 `c` 由下标 `(c - 1) % len` 的节点负责）。

同一连接按顺序一问一答，请求为 `{"rpc": {...}}`，成功返回 `{"ok": {...}}`，拒绝返回 `{"error": "rejected"}`：

| `op` | 请求字段 | 响应字段 | 语义 |
| --- | --- | --- | --- |
| `scene.publish` | `op, epoch, sequence, actors` | `boot, sources` | 全量替换本节点在该负责人名下的在场角色（最多 512 人；空数组清空） |
| `scene.renew` | `op, epoch, sequence, boot` | `boot, sources` | 无位置变化时携带负责人 `boot` 标识续租 |
| `scene.read` | `op, source` | `revision, actors` | 拉取 `source` 节点中与调用方同场景同频道的角色列表 |

- **序号与租约**：`(epoch, sequence)` 严格递增（`1..2^63-1`），节点重启递增 `epoch`。参考实现每 300 ms 采样，租约 6 s 超时清除；续租被拒或负责人 `boot` 变化时重新执行 `scene.publish`。
- **`actors` 行格式**：`[uid, scene, channel, name, character, level, weapon, position, rotation]`，其中 `position` 与 `rotation` 均为 `[x, y, z, decimal_places]`（`int32 × 3 + 0..9`）。
