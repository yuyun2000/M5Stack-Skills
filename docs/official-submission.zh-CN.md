# M5Stack 插件交付与上传

2026 年 12 月 23 日 · 候选版本 1.0.0 · 历史构建记录

> 当前候选包及提审清单已移至 [M5Stack-Plugin](https://github.com/yuyun2000/M5Stack-Plugin)。以下步骤用于复现本仓库的历史版本。

**历史归档为 `m5stack-1.0.0.zip`。** 这份 Codex 格式的候选包使用标识 `m5stack`、显示名 M5Stack 和 Developer Tools 分类。四个 Skill、一个远程 MCP、英文主文案、简体中文翻译、三个起始提示词、八个审核用例和发布说明都在包内。发布者以 OpenAI 后台的实际认证结果为准。已有个人分发包和 Hub 单包各有独立用途。

1. **选择主体。** 打开 [组织设置](https://platform.openai.com/settings/organization/general)，确认 M5Stack 公司组织、项目和企业认证。提交人应为组织所有者或拥有 [Apps Management Write](https://platform.openai.com/settings/organization/people/roles) 权限。此次只核对了公开入口，尚未确认登录账号、企业认证或是否已有公司草稿。先在公司项目检查有无同名插件，避免重复创建。
2. **创建草稿。** 打开 [Plugins](https://platform.openai.com/plugins)，选择 **Upload new or existing plugin**，核对 **Developer identity**，点击 **Upload plugin** 并选择 ZIP。首次上传就包含远程 MCP，平台目前不支持给现有的纯 Skills 插件追加 MCP。打开 **Metadata & Skills**，检查四项 Skill 和元数据。遇到问题用 **Copy issues** 带回开发环境，修正源码再打包。
3. **连接域名。** 在 **MCPs** 选择 `m5stack-docs`，点击 **Connect**。核对 `https://mcp.m5stack.com/mcp` 和匿名认证 `none`。请域名维护人按页面指定的 HTTPS 地址提供 `/.well-known/openai-apps-challenge`，响应正文仅包含平台给出的校验值。若已有其他应用使用该地址，保留原值并选用平台允许的其他域名。通过后检查工具扫描结果，应出现 `knowledge_search`、`knowledge_answer` 和 `knowledge_feedback`。工具名、必填参数及现有 SSE 接入继续兼容。
4. **补齐公开披露。** 在提审前完成下方公司核对项。当前 ZIP 引用的官网文档、联系、商城隐私和条款网址均返回 HTTP 200，后两项对插件的适用性尚待公司确认。公司若提供新链接或图标，编辑 `submission/m5stack/plugin.json` 并重新构建。避免选择个人身份或个人仓库政策。
5. **录制实际体验。** 在安装了该候选包的干净会话中执行随包的五个正向和三个反向用例，另演示一次固件查询。按随附的 [验收用例](official-review.md) 逐项记录。打开 **Metadata & Skills → Review information → Review details**，核对导入项，填写审核人员能直接访问的真实视频 URL，保存后再用未登录窗口验证。测试用例由 ZIP 管理，修改需要重新上传。匿名服务无需提交账号密码。
6. **提审和发布。** 解决必修项和扫描问题，确认可用地区及实际声明。获公司授权后选择 **Submit for review**，跟踪 **Review status**。审核通过后再由公司选择 **Publish plugin**，验证公开目录链接、全新安装和三项工具。当前没有在 OpenAI 建草稿、提审或发布。

**公司核对项**

| 负责人 | 需要确认的内容 |
| --- | --- |
| 组织管理员、品牌团队 | 发布主体和目录名称，支持入口，现有原创电路图标能否作为正式图标。当前图标并非公司商标。 |
| 服务负责人、隐私负责人 | 核对检索和问答输入、反馈、IP、客户端信息及加盐指纹等实际记录范围，说明各类数据的用途、接收方、留存期限、用户选择与删除途径。确认隐私页和服务条款覆盖插件，必要时发布专页。 |
| M5Burner 团队 | 确认公开目录自动查询可用于正式插件。自动查询依赖 Python 3.10+、Playwright 和 Chrome 或 Chromium。缺少执行环境时使用网页核对。建议后续提供稳定的官方只读服务，方便移动端使用。 |
| 测试与发布人员 | 在目标客户端完成真实安装、用例和录屏，并检查移动端无法执行本地脚本时的网页指引。核对公开支持页面可用性。 |

**已验证的内容**

- Hub 在北京时间 10:46:32 上传固件新版本。合并版于 10:57:53 推回 Hub，响应 201。四个包回下载的 448 个文件都与本地一致。其余三个 Skill 此轮无差异。四项官方 Skill 格式检查、仓库校验和 ZIP 逐文件比对通过。
- 固件执行 15 项离线测试。上游版和合并版各跑完 19 次公网查询，覆盖 13 个公开命令。CoreS3 的列表、详情、70 条历史和 UIFlow2 最新清单交叉核对为 v2.5.6。查询时共见 59 个设备、每种语言 18 个分类、55 条 UIFlow2 记录。名称、型号标识、空结果、分页、开发者、榜单、意图检索和按设备推荐均完成检查。回下载版另查 Cardputer ADV 成功。以上为当日快照。
- 新上游移除了两个旧命令。为保留调用接口，合并版在兼容 GET 部署上保留 `recommended` 和 `comments`，路由和参数经过模拟测试。访问默认公网时本地返回 `UNSUPPORTED_PUBLIC_FEED`，不会发起这两种请求。按设备推荐使用 `recommend-device`。未下载固件或烧录实物。
- 本地 Codex 0.175.0 读取解压目录，正确识别四个具名 Skill 和一个 MCP。公网健康正常，通过候选配置直接完成工具发现、五次知识检索和一次 FAE 问答。仅保留工具名、状态、长度和关键词命中，反馈写入只测模拟队列。尚未进行已安装插件的模型选工具验收。
- 两次独立构建字节一致。456 个文件，含 448 个 Skill 文件。解压后运行文档查找，命中显示 API，17 个界面示例语法通过。前轮虚拟 CoreS3 仪表盘和 StickS3 Widgets 沙漏正常，CoreS3 和 Core2 的 LVGL 沙漏显示异常。实体设备未验证。

**维护方式**

公司包在 Skills 仓库根目录执行 `python3 -B scripts/build_m5stack_submission.py --output-dir /path/to/new-output`，选择仓库外的全新目录。模板位于 `submission/m5stack/`，构建后生成 `.codex-plugin/plugin.json` 和 `.mcp.json`。个人分发仍使用 `scripts/build_distribution.py`。修改 Skill 或目录材料时递增版本并上传完整包。相同 URL 和认证下仅更新远程工具，可在 MCP 页面重新扫描。

[官方提交流程](https://developers.openai.com/plugins/deploy/submission) · [插件规范](https://developers.openai.com/plugins/plugin-guidelines) · [常见验证错误](https://developers.openai.com/plugins/deploy/submission-errors)
