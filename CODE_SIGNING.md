# Code signing policy · 代码签名政策

**[English](#english) · [简体中文](#简体中文)**

## English

**Status: no release is signed yet.** We plan to apply to SignPath Foundation, which decides whether to accept a project. The rules below take effect with the first signed release. Until then, follow [If Windows stops it](docs/guide.md#if-windows-stops-it).

Once the project is accepted, this statement applies:

> Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by [SignPath Foundation](https://signpath.org).

Windows will then show **SignPath Foundation** as the publisher. It holds the certificate and does not write or maintain AI Cottage. A signature shows where a file was built and that nobody changed it afterwards. Windows may still warn about a new file for a while.

### What gets signed

Only programs compiled from this repository:

| File | Source |
| --- | --- |
| `AI-Cottage-<version>-setup.exe` | [windows/Setup.cs](windows/Setup.cs) |
| `AI Cottage.exe`, the launcher inside it | [windows/Setup.cs](windows/Setup.cs) |
| `ApprovalWatch.exe`, the approval checker | [ApprovalWatch.cs](windows/ApprovalWatch.cs) |

Python, Tcl/Tk and other libraries come from their own projects. They keep whatever signature they arrive with and are never signed in our name. Their exact versions are pinned in [windows/runtime.sha256](windows/runtime.sha256). A ZIP file cannot carry this kind of signature, so check it against SHA256SUMS.txt.

### Who does what

| Role | Who | Duty |
| --- | --- | --- |
| Committer and reviewer | [@longlook2](https://github.com/longlook2) | Maintains the source. Reviews every change from anyone else before it is merged. |
| Approver | [@longlook2](https://github.com/longlook2) | Approves each release by hand before it is signed. |

Everyone with a role uses multi-factor authentication on GitHub and SignPath.

### How a release is signed

1. The change is reviewed, and the release check and the whole test suite pass.
2. GitHub Actions builds the files from a tagged commit in this repository. Files built on a personal computer are not signed.
3. The approver compares the version, commit and file list, then approves that one release.
4. The signed files are published on the Releases page with new checksums.

### Privacy

This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it.

Weather, usage reading, approval alerts, Gemini activity and Gemini quota start off. Team tasks, model downloads and Notion previews run only when you ask. [Privacy](PRIVACY.md) lists what each one reads and sends. The services you connect have their own privacy policies.

### Changes to your PC

The installer works for the current user and needs no administrator rights. It adds the program folder, shortcuts and an entry in Installed apps. Uninstall from there. Saves stay until you delete them. The [Windows guide](windows/README.md) has the details.

### Report a problem

If a signed file looks wrong, do not run it. Report it privately as described in [Security](SECURITY.md). You can also write to SignPath, whose contact address is in its [terms](https://signpath.org/terms). If a signed release turns out to be harmful, we remove the download, say so on the Releases page and help SignPath investigate.

## 简体中文

**现状：目前没有任何版本签过名。** 我们打算向 SignPath Foundation 申请，能不能通过由他们决定。下面的规则从第一个签名版本开始执行。在那之前，请看 [Windows 拦住了怎么办](docs/guide.zh-CN.md#windows-拦住了怎么办)。

申请通过后，适用这句声明：

> 免费代码签名由 [SignPath.io](https://about.signpath.io) 提供，证书来自 [SignPath Foundation](https://signpath.org)。

到时 Windows 显示的发布者是 **SignPath Foundation**。证书归它所有，它不编写也不维护 AI Cottage。签名说明文件从哪里构建，之后没有被人改过。新文件在一段时间内仍可能被 Windows 提醒。

### 签哪些文件

只签用本仓库源码编译出来的程序：

| 文件 | 源码 |
| --- | --- |
| `AI-Cottage-<版本>-setup.exe` | [windows/Setup.cs](windows/Setup.cs) |
| 安装包里的启动程序 `AI Cottage.exe` | [windows/Setup.cs](windows/Setup.cs) |
| 审批检查程序 `ApprovalWatch.exe` | [ApprovalWatch.cs](windows/ApprovalWatch.cs) |

Python、Tcl/Tk 和其他库来自各自的项目，原来有没有签名都保持原样，不会用我们的名义去签。具体版本锁定在 [windows/runtime.sha256](windows/runtime.sha256)。ZIP 不能带这种签名，请用 SHA256SUMS.txt 核对。

### 谁负责什么

| 角色 | 人 | 职责 |
| --- | --- | --- |
| 提交和审核 | [@longlook2](https://github.com/longlook2) | 维护源码。别人提交的每处修改，都先审核再合并。 |
| 批准签名 | [@longlook2](https://github.com/longlook2) | 每个版本签名前，都亲自批准。 |

担任角色的人，GitHub 和 SignPath 账号都要开启多重验证。

### 一个版本怎么签名

1. 修改经过审核，发布检查和全部测试通过。
2. GitHub Actions 用本仓库里打了标签的提交构建文件。个人电脑上构建的文件不签名。
3. 批准人核对版本、提交和文件清单，只批准这一个版本。
4. 签好的文件和新的校验值一起放到 Releases 页面。

### 隐私

除非使用者或安装者明确要求，本程序不会向其他联网系统传送任何信息。

天气、用量读取、审批提醒、Gemini 动作和 Gemini 额度默认关闭。团队任务、模型下载和 Notion 预览只在你要求时运行。每项功能读取和发送什么，写在[隐私说明](PRIVACY.md)里。你连接的服务有各自的隐私政策。

### 对电脑的改动

安装程序只装到当前用户，不需要管理员权限。它会添加程序文件夹、快捷方式和「已安装的应用」里的一项，也从那里卸载。存档会保留，直到你自己删除。详见 [Windows 指南](windows/README.md)。

### 报告问题

签过名的文件如果看起来不对，请不要运行，按[安全说明](SECURITY.md)私下报告。也可以联系 SignPath，联系方式在它的[条款](https://signpath.org/terms)里。如果签过名的版本被证实有害，我们会撤下下载、在 Releases 页面说明，并配合 SignPath 调查。
