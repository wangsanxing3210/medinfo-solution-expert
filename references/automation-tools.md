# 离线校验工具说明（V3.4.0）

Python 3.10+，仅标准库，无网络，无依赖安装；仅使用经授权、脱敏的项目输入。工具不读取原始 Word/PDF/Excel、不联网、不自动验证政策或价格；先由专家按实读来源整理结构化输入，保留原始材料、版本及证据定位。样例为合成数据，不能作为市场报价。输出文件必须为新路径，不能覆盖原始输入。使用宿主工具时实际运行并核对输出，不能把下面命令当成已经执行。

```bash
python scripts/check_budget.py assets/budget-check-example.json
python scripts/check_trace.py assets/trace-check-example.json
python -m unittest discover -s tests -p 'test_*.py'
```

两种校验CLI退出码：0=未发现所检查范围的问题；1=有需复核问题（仍输出JSON）；2=输入或执行错误。报告可用 `-o 新文件.json` 保存。原有 score_audit.py 的评分规则和退出码不变。

## 预算校验
以样例JSON复制为项目底稿。顶层 version、scope、currency=CNY、amount_unit=yuan、tax_basis=inclusive/exclusive 必填；同一文件统一税口径，含税与不含税转换、税率、发票及取整政策由人工确认；不自动加税。每行 id 唯一，year/category/package/description/unit/calculation_basis/cost_scope_key 为非空文本，evidence 为实际证据定位数组。相同年度同cost_scope_key 提示疑似重复（合理分摊也需人工解释）；不同键不代表不重复。金额及数量输入十进制字符串，未知为null，不使用浮点数；非负、有限、单值不超过1e18、最多12位小数。脚本统一逐行四舍五入到分再汇总，其他取整规则应另行手工复核。
- method=quantity：quantity × unit_price × periods；数量已含周期时 periods="1"。method=rate：base × rate_fraction（百分数转换为0至1小数）。method=manual：manual_amount 为特殊公式的人工计算结果，始终发出需人工复算提示。所有方式用 declared_amount 对比行申报额；declared_total 对比合计。未知行不计入已知小计，不提供完整总额。
- previous（可选）：前版 version、currency、amount_unit、tax_basis（与新版相同）及 rows（每项id/amount，统一取整到分或null）。按稳定ID比较增删及金额变化，change_reasons 记录变更原因、确认状态与影响。差额为旧版减新版；新增旧值0、删除新值0仅用于版本差额；真实未知保持null。前版金额是输入的已核对结果，不代替前版独立复算或审批。
- 输出：行金额、已知小计、完整总额或null、各维度小计与未知数、差额、问题代码。即使完整总额非空，也可能有人工公式待核验、证据缺失等问题，不等于正式预算。税、费率合法性、跨年TCO覆盖、费用重复、合同与审计必须另行人工核对。

## 追溯校验
顶层 version/scope/stage/investment_applicable；stage 取 design/budget/contract/acceptance（其他阶段使用对应底稿人工检查）。items 每项 id 以 kind 加连字符开头，kind 取 REQ/DES/WBS/BUD/ACC/CON/EVD/POL/PRICE/PKG/CHG/RISK/ADR；state 为 active/excluded，excluded 必填 reason；owner/source 为责任及原始证据定位。REQ required 布尔值，投资适用时另填 budget_required（false 给 budget_exclusion_reason）；合同或验收阶段另填 contract_required（false 给 contract_exclusion_reason）；EVD evidence_state=planned/actual。links 为两元素ID数组，每条无向直接关系只录一次。
- 设计起检查活跃REQ与DES/WBS/ACC，反向检查设计、实施及验收的需求来源；预算阶段检查适用BUD及PRICE或POL；合同阶段检查适用CON/ACC/BUD；验收阶段ACC需关联实际EVD而非计划。共享预算行可关联多个REQ。若需检查单个阶段/采购包，明确scope及实际覆盖，不得将局部结果视为全项目通过。
- 输出问题：重复引用、悬空引用、排除项引用、关键需求被排除、无成本/无合同理由缺失、阶段关系缺失、证据计划冒充实际等。脚本不能判定关联语义是否正确、真实证据是否充分、需求是否完整，不能代替专业评审和G10。

## 证据及招标矩阵检查（V3.4.0）
```bash
python scripts/check_evidence.py assets/evidence-check-example.json
python scripts/check_bid.py assets/bid-check-example.json
```
按样例录入已实际查得的证据和已提取的条款，分别参阅 evidence-bank.md 与 bid-document-review.md。两个工具同样使用 0/1/2 退出码，输出JSON至标准输出，可重定向至新路径。不自动搜索法规、识别原始文档、判定价格可比性或预测中标。对未知与待确认状态，须人工完成后才进入正式交付。
