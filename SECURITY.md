# 安全策略

## 报告漏洞

请通过 GitHub 的 [私密漏洞报告](https://github.com/Dragon-01-you/repo-optimization-kit/security/advisories/new) 提交，不要开公开 issue。

- 首次响应：7 个工作日内
- 修复或缓解方案：30 天内给出

## 密钥安全

本工具的全部脚本在设计上不需要任何密钥。唯一的可选凭据是 `GITHUB_TOKEN`，
仅用于 `audit.py --remote`、`benchmark.py`、`metrics.py` 读取公开元数据。

- 通过环境变量传入，不写入任何文件
- `metrics.py` 与 `audit.py` 会把失败标为环境限制，不会把 token 写进产物
- 仓库的 `.gitignore` 已排除 `.env` / `*.key` / 审计产物

## 已知限制

`voice.py` 与 `positioning.py` 是启发式判定，存在误报与漏报。
它们是**建议工具**，不是自动审批门禁——请勿在未复核的情况下据此拒绝他人的贡献。
