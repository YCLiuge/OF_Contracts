# 开放空间统一协议 · OF Contracts

本仓库是 OF_SF、登陆器与 overfiled-mod 共同使用的社区协议标准。当前发布版本为 **0.1.0**。实现对接时固定到 [v0.1.0](https://github.com/YCLiuge/OF_Contracts/tree/v0.1.0)，开发中的修订在 `main`。

| 要做的事 | 从这里查 |
| --- | --- |
| 让登陆器或 Mod 发现区服能力、读取扩展目录 | [HTTPS 交互约定](docs/catalog-v1.md) · [OpenAPI](v1/openapi.json) |
| 发布一项指南或本地小游戏入口 | [可编辑目录示例](examples/catalog.json) · [目录 Schema](v1/catalog.schema.json) |
| 按请求名查编号、消息字段、回包证据 | [原生 PC 档案](v1/native/README.md) · [消息表](v1/native/messages.csv) · [Protobuf](v1/native/net.proto) |
| 让两个区服节点同步公共场景的玩家 | [可选节点协议 OF-SF/WORLD/1](docs/scene-peer-v1.md) |
| 更新协议后做兼容性验收 | [固定响应样本](tests/vectors) · [实现基线与维护步骤](#维护) |

## 本地验收

使用 Python 3.11 或更高版本，在仓库根目录运行。安装依赖后，两项检查均可离线执行。

```sh
python -m pip install -r requirements.txt
python tools/check.py
python tools/check_native.py
```

要核对另一套实现，将区服返回的两份 HTTP 响应正文原样保存，再运行 `python tools/check.py --pair realm.json content.json`。固定样例同时覆盖空目录、中文和换行；负向用例检查摘要、大小、重复键与版本等错误。

## 维护

1. 改目录字段或能力时，同步修改 [OpenAPI](v1/openapi.json)、[区服声明 Schema](v1/realm.schema.json)、[目录 Schema](v1/catalog.schema.json) 和响应样本。样本中的摘要按实际传输字节计算。
2. 改原生映射时，在原生档案记录客户端构建、数据来源和参考实现提交。将编号与字段对照结果和实际玩法测试分别登记。
3. 用下表中的消费端核对变更，再发布新的版本标签。已发布标签用于复现。新的业务写入接口需要另行定义身份、状态归属、重试和回执语义，再声明相应能力。

| 已核对实现 | 接入范围 |
| --- | --- |
| [OF_SF · af82cad](https://github.com/YCLiuge/OF_SF/tree/af82cad4e56c4e57ad9f26d39f019ffa149708d7) | 发布目录，处理原生客户端请求，提供可选场景节点实现 |
| [登陆器 r8 · da4711b](https://github.com/YCLiuge/OF_SF_Launcher/tree/da4711bb30bd86a29315f7c3dcc5c6b68bdd0518) | 在「测试区服连接」中核对能力和目录；账号及进图票据沿用区服接口 |
| [overfiled-mod 适配 · PR #1](https://github.com/jianx14/overfiled-mod/pull/1) | 验证同一目录，显示指南，选择本机已注册的小游戏入口 |

公共 HTTPS 接口沿用 OF_SF 已部署的 `ofsf.extensions.v1`，设计参考 OF-Contracts v0.1.0 候选方案。背包、经济与角色存档由各自游戏后端维护。仓库采用 [GPL-3.0](LICENSE)，原生注册表与 Protobuf 的上游来源和授权见[原生档案说明](v1/native/README.md)。
