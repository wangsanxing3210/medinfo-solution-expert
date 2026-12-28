# 医疗信息化解决方案专家 · medinfo-solution-expert

[![Version](https://img.shields.io/badge/version-3.4.0-blue)](VERSION)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Source](https://img.shields.io/badge/source-GitHub-black)](https://github.com/wangsanxing3210/medinfo-solution-expert)

面向中国医疗信息化售前、医院信息中心、卫健主管部门和咨询团队的 Agent Skill，提供需求调研、解决方案设计、方案评审与优化、技术投标、投资估算、实施与验收等能力。V3.4.0 基于 V3.3.0 保留全生命周期能力及G1–G10，新增可填写的Excel预算工作簿、属地政策和市场价格证据管理、可研初设、绩效评级与招标条款深审，以及证据/投标矩阵校验工具；保留通用源码和 WorkBuddy 双端构建。

**项目维护者：** Michael（GitHub：[@wangsanxing3210](https://github.com/wangsanxing3210)）  
**原始项目：** [wangsanxing3210/medinfo-solution-expert](https://github.com/wangsanxing3210/medinfo-solution-expert)  
**许可证：** [MIT](LICENSE)  
**版本记录：** [CHANGELOG.md](CHANGELOG.md) · **来源说明：** [PROVENANCE.md](PROVENANCE.md)

## 核心能力

| 任务 | 默认交付 |
| --- | --- |
| 需求调研与诊断 | 项目卡、现状与差距、访谈清单、建设优先级 |
| 规划与设计 | 业务、应用、数据、集成、技术、安全架构及建设范围 |
| 方案编撰与深化 | 决策简报、完整建设方案、专项技术设计、需求追踪 |
| 审核与优化 | 证据定位、风险分级、改稿、预评分和遗留事项 |
| 技术投标与选型 | 需求响应矩阵、证据缺口、偏离风险、比较与取舍 |
| 投资估算与实施 | 数量和单价、TCO、分期路径、工作包与验收矩阵 |
| 预算编制与财评审计 | 省、市、县现行依据核验、分项量价费测算、财评答辩、审减桥接、合同与审计证据追溯、G8门禁 |
| 政策与合规 | 官方原文核验、适用范围、数据安全与医疗 AI 风险 |
| 全生命周期工程化 | 存量利旧与比选、采购合同、临床连续性、容量、运营退出及跨工件追溯 |
| 离线校验 | 标准化预算复算、审减差额、需求与验收关系检查（仅输入校验） |
| 实操深化 | 八表预算工作簿、价格证据与政策台账、可研初设交付、绩效与评级证据、招标矩阵审阅 |
| 汇报与交付 | Markdown、Word 或 PPT（后两者依赖宿主真实生成能力） |

保留 V3.0 的 19 类场景、核心系统和专项知识库，覆盖智慧医院、电子病历、互联互通、医共体、区域卫生、医保、药学供应链、AI、中医、数据安全与信创。历史知识库为检索线索和设计参考，不代表已经核实的现行政策、产品能力或项目事实。

## 快速开始

### 方式 A：安装通用 Agent Skill

```bash
git clone https://github.com/wangsanxing3210/medinfo-solution-expert.git
```

使用本地升级包时直接解压，不需要克隆远程仓库；远程仓库未必含本版本。将仓库目录 `medinfo-solution-expert/` 放入支持 `SKILL.md` 规范的宿主所配置的技能目录。不同宿主的安装位置、工具权限、触发机制和兼容性可能不同，以实际宿主文档为准。安装时确保目录根部的 `SKILL.md` 可被读取；不要把 WorkBuddy 专家 ZIP 当作通用技能目录。

在对话中直接提出任务，例如：

- 为某县人民医院编制智慧医院初步方案：已有 HIS、PACS，电子病历目标四级；给出建设差距、分期和验收路径。
- 审核已有方案，定位未核验政策、数据安全风险、接口边界及预算合计问题。
- 根据招标文件形成技术应答矩阵，标记关键证据缺口和偏离风险。
- 为某省某市某县财政资金医共体项目编制预算：核验属地标准、量价依据、模拟财评和审计证据计划。
- 为紧密型县域医共体设计共享平台及成员机构系统改造边界。

### 方式 B：构建 WorkBuddy 专家包

需要 Python 3.10 或更高版本，无须安装第三方依赖。克隆仓库后进入根目录，执行：

```bash
python scripts/build_workbuddy.py
```

生成 `dist/medinfo-solution-expert-v3.4.0-workbuddy-expert.zip`。该 ZIP 使用独立专家结构（`.codebuddy-plugin/`、`agents/`、`avatars/`、`skills/`），并按 WorkBuddy 配置补充中英文展示字段。请按 [WorkBuddy 开放平台文档](https://open.workbuddy.cn/docs/expert) 的当前要求导入或提交。原作者邮箱未提供，若平台要求请由维护者补充，不得编造。**未在真实客户端导入测试，未取得市场审核通过证明。**

## 仓库结构

```text
medinfo-solution-expert/
├── SKILL.md                     # 唯一业务运行入口
├── README.md                    # 项目说明
├── CHANGELOG.md                 # 历史版本和变更
├── LICENSE                      # MIT 许可证
├── VERSION                      # 发布版本
├── PROVENANCE.md                # 来源、许可和权属说明
├── agents/openai.yaml           # 通用技能展示元数据
├── references/                  # 按需加载的知识与工作流
├── assets/                      # 模板、例子和输入样例
├── scripts/                     # 评分、校验、发布构建
├── tests/                       # 单元测试、人工场景回归
├── integrations/workbuddy/      # WorkBuddy 平台适配素材
├── docs/                        # 发布及维护说明
└── .github/workflows/ci.yml      # 自动校验工作流
```

## 开发与验证

在仓库根目录执行（Python 3.10+）：

```bash
python scripts/validate_source.py
python -m unittest discover -s tests -p 'test_*.py'
python scripts/score_audit.py assets/audit-input-example.json
python scripts/check_budget.py assets/budget-check-example.json
python scripts/check_trace.py assets/trace-check-example.json
python scripts/check_evidence.py assets/evidence-check-example.json
python scripts/check_bid.py assets/bid-check-example.json
python scripts/build_workbuddy.py
```

自动校验仅检查文件结构、版本、资源引用、已知错配编号回归、评分、预算算术、追溯关系及分发一致性，不证明政策合规、模型实际效果或市场准入。45 个业务场景的人工回归检查见 [tests/scenario-regression.md](tests/scenario-regression.md)。发布操作及 Git 命令见 [docs/RELEASING.md](docs/RELEASING.md)。

## V3.4.0 实操资源

- [Excel预算工作簿](assets/medinfo-budget-workbook-v3.4.0.xlsx)：八个工作表，60行初始录入空间，保留量价费、已知小计与审减差额公式；无当地费率预填，扩展时同步更新公式范围。
- [证据库](references/evidence-bank.md)、[阶段交付](references/stage-deliverables.md)、[绩效及评级](references/performance-and-rating.md)、[招标深审](references/bid-document-review.md)。离线工具只检查已整理的数据，不自动读取原始扫描文件或核实法规与价格。

## 使用边界

- 对项目事实、假设、设计建议、待核验事项明确分层；涉及正式政策引用应回到主管部门原文及项目属地核验。
- 不接收或复述可识别的真实患者资料，不外传客户敏感信息；不替代医疗诊断、法律意见、合规认证或人工招投标审查。
- 示例不代表真实业绩或采购报价；不编造资质、性能、接口、承诺及评级通过结果。
- Word/PPT 不含独立转换器，依赖宿主实际工具；无工具时提供 Markdown 或逐页演示稿。

## 贡献与许可

欢迎提交 [Issues](https://github.com/wangsanxing3210/medinfo-solution-expert/issues) 或 Pull Requests。政策变更请附官方原文、适用范围与实际核验日期；新增案例请使用合成/脱敏资料，标明来源和许可；不得提交患者数据、客户秘密或账号凭据。保留原有 MIT 版权及许可通知。详见 [LICENSE](LICENSE) 与 [PROVENANCE.md](PROVENANCE.md)。
