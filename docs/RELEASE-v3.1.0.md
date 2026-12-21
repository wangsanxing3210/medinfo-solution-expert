# v3.1.0 — GitHub 源码与 WorkBuddy 双端发布

## Added

- 统一 GitHub 源码入口，新增 `VERSION`、来源与许可说明、发布维护指引和 GitHub Actions 静态验证流程。
- 新增 WorkBuddy 可重复构建脚本、适配配置、结构检查与产物 SHA-256 校验文件。
- 补充通用 Skill 展示元数据，增加源码及导出测试。

## Changed

- 以 V3.0.0 为业务基线，完整保留核心工作流、19 类场景及专业参考资源；`SKILL.md`、`references/`、`assets/` 回归 GitHub 仓库根目录。
- WorkBuddy 专家清单、Agent 与头像放入 `integrations/workbuddy/`，发布包由同一份 Skill 生成；适配层补充平台中英文展示元数据。
- README 更新为跨宿主安装、使用、测试与发布说明；保留原项目作者、仓库地址、历史变更与 MIT 许可。

## Known limitations

- 未完成全量政策逐条复核、WorkBuddy 客户端导入及真实模型场景回归；Word/PPT 依赖宿主工具。
- 本次不是重写 Git 历史，也不是平台市场审核通过证明。
