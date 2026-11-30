# 场景节点互联 `OF-SF/WORLD/1`

**可选实现档案。** 基础约定对应 OF_SF 的 `af82cad`。按频道分配负责节点的扩展已在 `108bb5a` 实现。玩家、登陆器和 Mod 继续使用各自原有的入口。实现公共 HTTPS 内容接口即可独立使用内容目录。

## 节点握手

1. 双方预先约定世界、成员、各成员的原生角色 UID 闭区间，以及公共场景归属。基础配置为每个场景指定一个负责节点。世界名和节点名匹配 `[a-z][a-z0-9-]{0,31}`。UID 区间互不重叠，在 `1..4294967294` 以内。场景键使用十进制正整数字符串，无前导零，最大 `2147483647`。
2. 使用专用 TCP 端口和双向 TLS 1.2 或以上。拨号方验证主机名，双方按预配叶证书 DER 的 SHA-256 指纹识别节点。交换的 JSON 对象以四字节大端无符号整数标注随后 UTF-8 正文的字节数。握手正文为 1–512 字节，其余帧为 1–262144 字节。拒绝重复键及 NaN、Infinity。
3. 拨号方先发 `{"wire":"OF-SF/WORLD/1","node":"east","manifest":"…"}`，接收方核对后按同一格式回复自己的节点名。三字段、版本和摘要须严格匹配，节点名须与对端证书对应。通过后可用 `{"ping":1}` 检查连接，预期 `{"pong":1}`。

`manifest` 是 `[世界名,节点映射,场景映射]` 的 SHA-256 小写十六进制值。节点映射各项为 `"节点名":["指纹",最小UID,最大UID]`，场景映射各项为 `"场景ID":"节点名"`。将对象键按 ASCII 字典序递归排列、数组保持原序，生成无空格、无换行的紧凑 ASCII JSON 后计算摘要。地址、端口和本机路径可以因部署位置而异。[摘要算法](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/app/federation_topology.py) · [传输与握手](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/app/federation_world.py)

## 在场角色同步

支持频道分配的节点可按公共频道指定负责人。此可选配置将场景映射的值写为有序节点数组，例如 `"9999":["west","east"]`。每个名字必须已在节点映射中登记，数组非空且名字互异。频道号为 `c` 时，负责人是下标 `(c - 1) % 数组长度` 的节点。发布、读取和接收方校验均按该归属处理。摘要包括完整数组及其顺序，节点之间须使用同一配置。与仅支持固定版本的节点互通时使用原有字符串写法。原有握手、操作字段、租约和单次发布上限均适用。[频道归属实现](https://github.com/YCLiuge/OF_SF/blob/108bb5a1af1c2deb46eeac1106b7d14c87d190aa/OverField-Server/app/federation_topology.py)

节点向指定场景负责人发送 `{"rpc":{…}}`。同一连接按顺序一问一答。成功回复 `{"ok":{…}}`，业务拒绝回复 `{"error":"rejected"}`。连接中断时请求可能已经生效。

| 操作 | 请求对象的全部字段 | 成功响应的内容 |
| --- | --- | --- |
| `scene.publish` | `op, epoch, sequence, actors` | `boot, sources`。用完整列表替换本来源在该负责人名下的角色，空列表清除本来源的角色。 |
| `scene.renew` | `op, epoch, sequence, boot` | `boot, sources`。用上次收到的负责人启动标识续租。 |
| `scene.read` | `op, source` | `revision, actors`。读取指定其他来源中、与调用方同场景同频道的角色，没有交集时返回 `{"revision":0,"actors":[]}`。 |

- `epoch` 和 `sequence` 是 `1..2^63−1` 的整数。每个来源发往同一负责人的二元组须严格递增，来源重启后增加 `epoch`。收到续租拒绝或无法确认时，以更新序号重新发送完整列表。负责人重启、租约过期或来源更换 `epoch` 后须先完整发布。
- `sources` 将有共同房间的其他来源映射到其修订号。将 `boot` 当作不透明字符串。启动标识、自己的房间集合或来源修订号变化时重新读取，从 `sources` 中消失的来源应移出本地视野。
- 修订号可针对接收节点和来源节点这一对分别维护。缓存键应包含负责人、启动标识和双方身份。在不同接收节点之间比较同一来源的修订号没有协议意义。[修订号实现](https://github.com/YCLiuge/OF_SF/blob/108bb5a1af1c2deb46eeac1106b7d14c87d190aa/OverField-Server/app/federated_scene.py)
- `actors` 每次最多 512 行。每行依次为 `[uid,scene,channel,name,character,level,weapon,position,rotation]`。UID 属于已认证来源，同批唯一，场景由接收方负责，频道在约定的公共频道区间内。名字长 1–64 个 Unicode 码点，排除 U+0000–001F 和代理码点。`character` 为非零 uint32，等级和武器为 uint32。两个向量均为 `[x,y,z,decimal_places]`，前三项为 int32，末项为 0–9。整数不能用布尔值代替。

OF_SF 参考实现每约 300 毫秒采样，6 秒租约到期后清除远端在场状态。同步内容限于主控探索员的显示和位置。账号、背包、交易、战斗、拾取仍由玩家所属节点处理。场景归属为静态配置，故障后按原归属恢复。[场景操作](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/app/federated_scene.py) · [原生游戏适配](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/app/federated_game.py)

## 验收

先验证有向节点互连、错误身份拒绝及中断恢复，再让两个节点上的角色进同一公共场景，检查进场、移动、切频道隔离、离场和重登。固定基线提供可运行的三节点传输和双区服原生测试。[传输测试](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/tests/test_federation_world.py) · [场景操作测试](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/tests/test_federated_scene.py) · [双区服测试](https://github.com/YCLiuge/OF_SF/blob/af82cad4e56c4e57ad9f26d39f019ffa149708d7/OverField-Server/tests/test_native_federation_e2e.py)
