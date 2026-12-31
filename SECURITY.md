# Security · 安全说明

- This beta is not code-signed. See the [code signing policy](CODE_SIGNING.md). Use a build you trust, or review and build the source. A checksum helps only if you trust where it came from. 测试版未签名，见[代码签名政策](CODE_SIGNING.md)。请用可信的安装包，或自行检查源码后编译。校验值的来源也要可信。
- Setup verifies pinned model downloads. A model you place by hand is checked by size only. CUDA tools run with your permissions. 向导会核对模型下载。手动放入的模型只检查大小。CUDA 工具以你的权限运行。
- Keys and team records use Windows DPAPI under your account. Other programs running as you may still reach them. Ordinary saves and backups are not encrypted. 密钥和团队记录由当前账户的 DPAPI 保护，同一账户的其他程序仍可能访问。普通存档和备份未加密。
- If a key leaks, revoke it at the provider. Deleting the local file is not enough. 密钥泄露时要到服务商处吊销，只删本地文件不够。
- Share code from a clean Git archive, never from a folder you have run. 分享源码请用干净的 Git 快照，不要打包运行过的文件夹。
- Report problems privately, using GitHub private vulnerability reporting when available. Include the version, Windows build and steps with made-up data. Never post keys, private tasks or raw logs. 请私下报告漏洞，附版本、系统和用虚构数据的复现步骤，不要公开密钥、私人任务或原始日志。

`scripts/check_release.py` catches common mistakes. Still review every staged file, the Git history and the final archive before publishing. See [Privacy](PRIVACY.md).
