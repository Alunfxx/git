# git

这个仓库用于存放本机 GitHub 访问辅助工具。

## 内容

| 文件 | 说明 |
|---|---|
| `github_hosts_guard.py` | 检测并自动切换 hosts 中 GitHub 的可用 IP（配合 Windows 任务计划使用） |
| `fix-github.bat` | 双击运行的启动脚本，会申请管理员权限执行上面的探测脚本 |
| `github_hosts_guard.log` | 守护脚本运行日志（仅本机） |

## 使用

1. 双击 `fix-github.bat`；
2. 在 UAC 弹窗中点“是”；
3. 脚本会检测当前 hosts 里的 GitHub IP，不可用时自动切换到候选池中可用的 IP，并刷新 DNS 缓存。

## 备注

- 访问 GitHub 推荐使用 [DevSidecar](https://github.com/docmirror/dev-sidecar)（本机已安装并开启系统代理）；
- `ca-bundle.crt`、`git-ca-bundle.crt` 是本机生成的证书链文件，已被 `.gitignore` 忽略。
