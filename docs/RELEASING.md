# 维护与发布

## 1. 在现有 GitHub 仓库中更新

请保留现有仓库的 `.git/` 目录和提交历史，不要重新初始化或强制推送。解压源码包，把 `medinfo-solution-expert/` 内的文件（包括隐藏的 `.github/`、`.gitignore`、`.gitattributes`）合并到现有仓库根目录。先检查本地未提交修改，备份后再合并；源包基于 V3.0.0 WorkBuddy 版本，未直接克隆并合并远程最新代码，若线上仓库含其他自定义文件请逐项保留或处理。

```bash
git status
git switch -c release/v3.1.0
# 将源码包内容合并到当前仓库根目录后：
python scripts/validate_source.py
python -m unittest discover -s tests -p 'test_*.py'
python scripts/build_workbuddy.py
git add -A
git diff --cached --stat
git diff --cached
git commit -m "release: v3.1.0 unify source layout and WorkBuddy packaging"
git push -u origin release/v3.1.0
```

在 GitHub 上创建 Pull Request，检查差异并合并至默认分支。若本地已有同名分支/标签，请先核对，不要强制覆盖。合并后从包含本次发布的提交创建标签：

```bash
git switch main
git pull --ff-only origin main
python scripts/validate_source.py
git tag -a v3.1.0 -m "Release v3.1.0"
git push origin v3.1.0
```

在 GitHub Releases 选择 `v3.1.0` 标签，标题为 `v3.1.0 — GitHub 源码与 WorkBuddy 双端发布`，正文参考 [RELEASE-v3.1.0.md](RELEASE-v3.1.0.md)。上传 `dist/medinfo-solution-expert-v3.1.0-workbuddy-expert.zip` 及对应 SHA-256 文件作为 Release Assets。GitHub 自动生成源码 ZIP/TAR，不需把构建产物提交进仓库。

## 2. 下次版本升级

更新 `VERSION`、WorkBuddy manifest 版本、README 版本徽章、PROVENANCE 当前版本、CHANGELOG 最新条目与发布说明；运行源码校验及单元测试，再构建平台包。`SKILL.md` 仅保留通用 frontmatter；平台展示字段由适配脚本注入，避免维护两份业务指令。更新知识库时保存出处及核验范围。CI 只做校验和构建，不自动发布或修改远程仓库。

## 3. 复核证据

真实 Git 历史、维护者账号、原始许可证、构建产物及 SHA-256 可供平台复核。哈希仅证明具体文件字节一致，不能单独证明著作权。不要上传账号密码或私密凭据。未通过的审核以平台人工复核结论为准。
