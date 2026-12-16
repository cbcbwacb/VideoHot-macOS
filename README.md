# VideoHot (macOS 社区适配版)

> **声明**：本仓库是第三方社区整理的 **macOS 适配版本**，**本仓库维护者并非原项目作者**。
> 原项目（Windows 原版）及核心产品设计、代码版权均归原作者 **[konlu](https://github.com/konlu)** 所有：
> - 原仓库地址：<https://github.com/konlu/VideoHot>

---

## 一、一键下载使用（小白推荐）

无需配置 Python、Node.js 或开发环境，直接下载打包好的 Mac 应用即可双击运行：

1. 前往本仓库右侧 **[Releases 页面](https://github.com/cbcbwacb/VideoHot-macOS/releases/latest)**，下载 `VideoHot-v1.0.12-macos-arm64.dmg`（双击打开将 `VideoHot.app` 拖入 `Applications` 即可，适用于 Apple Silicon M1/M2/M3/M4 芯片 Mac，已内置本地离线语音转写模型 SenseVoice + Silero VAD 与视频号连接助手）。
2. 双击启动 `VideoHot.app`。点击窗口左上角红叉或按 `⌘W` 会**隐藏到程序坞（Dock）继续后台运行**（不中断语音转写、雷达与视频号助手），点击 Dock 图标可随时恢复；按 `⌘Q` 完全退出并自动还原系统代理。
3. **如首次打开提示“无法验证开发者”或“应用已损坏”**（因未购买 Apple 开发者证书签名），打开「终端」执行下面一行命令后再双击打开：
   ```bash
   xattr -cr /path/to/VideoHot.app
   ```
   （可直接把 `VideoHot.app` 拖进终端窗口自动补全路径。）

---

## 二、快速上手教程

### 1. 连接微信视频号（3 步完成）

1. 打开 `VideoHot.app`，进入左侧 **「连接与设置 → 视频号」**。
2. **首次使用**：点击 **「1. 安装并信任根证书」**，在弹出的系统钥匙串 / 触控 ID 窗口确认授权（仅首次需要，完成后状态会显示「证书：已信任」）。
   - 如果系统提示无法交互，程序会自动打开「终端」填好 `sudo security add-trusted-cert ...` 命令，输入一次开机密码即可。
3. 点击 **「2. 启动视频号助手」**，然后打开 Mac 版微信并点开 **「视频号」** 窗口：
   - 如果之前已经开着「视频号」窗口，请**关闭「视频号」子窗口后重新点开**（不需要退出整个微信）。
   - 看到「视频号已连接（1 个活跃页面）」后，就可以在「对标账号」页搜索并添加视频号账号、同步作品列表、提取口播逐字稿与拆解分析了。

> **如果异常强退导致系统代理未自动恢复**：可在「连接与设置 → 视频号」点「停止助手并恢复代理」，或在「系统设置 → 网络 → Wi-Fi → 详细信息 → 代理」里关闭本地 `2025` 代理 / 自动代理配置即可。

### 2. 连接抖音与分析模型（可选）

- **抖音账号同步**：在「连接与设置 → 抖音」按页面内自带的 4 步指引，从浏览器开发者工具（`Cmd + Option + I` → Network → Fetch/XHR）复制已登录 `douyin.com` 的完整 `Cookie` 粘贴保存。
- **AI 拆解模型**：在「连接与设置 → 分析模型」填入服务商（如 DeepSeek / OpenAI）、模型名与 API Key（仅保存在本机）。如果只提取视频口播逐字稿，不填 API Key 也能直接使用内置离线模型转写。
- **Obsidian 知识库**：可在「连接与设置 → 知识库与本地存储」指定本机 Obsidian 目录，导出的拆解笔记会自动归档进去。

---

## 三、macOS 与 Windows 在视频号监听机制上的区别

| 维度 | Windows 原版（[konlu/VideoHot](https://github.com/konlu/VideoHot)） | macOS 适配版（本仓库） |
|---|---|---|
| **底层助手实现** | 内置第三方 Go + SunnyNet 编译的 `wx_channel.exe`，通过 Windows 系统代理与根证书（`SunnyRoot.cer`）拦截视频号流量。 | 由于 `wx_channel` / SunnyNet 官方未提供 macOS 可执行版本，本仓库在 `webapp/wx_helper_macos.py` 中用纯 Python 内置了完全兼容 `wx_channel v5.7.9` 协议的本地助手（含定向 HTTPS MITM 代理、WebSocket Hub、前端桥接脚本注入及 ISAAC64 视频解密）。 |
| **为什么不能只监听微信单进程？** | — | macOS 启用了 **SIP（系统完整性保护）** 与微信客户端的 **Hardened Runtime** 强签名加固，普通桌面应用无法像 Windows 底层驱动那样直接劫持单个 `WeChat` 进程的 socket 流量（除非使用需 Apple 开发者审批的 `Network Extension` 系统扩展）。因此 macOS 端同样基于本地代理 + 根证书信任实现。 |
| **系统代理接管与防断网策略** | 随应用自动启动并托管本地代理，一般常驻后台。 | 仅对当前活跃网卡生效，并采用**智能自适应模式**：<br>1. **未开第三方代理的普通用户**：自动启用 **PAC 定向分流**（`http://127.0.0.1:2025/proxy.pac`），仅拦截 `channels.weixin.qq.com` 与 `res.wx.qq.com`，其余 99.9% 的流量直连（`DIRECT`），不经过助手。<br>2. **正在使用 Clash / Shadowrocket / V2Ray 等代理的用户**：启动时自动检测原上游代理（如 `127.0.0.1:7897`），所有非视频号流量透明**级联转发回原代理**；若中途关闭原代理会自动回退直连，避免断网。<br>3. **退出自动还原**：停止助手或退出 `VideoHot.app` 时自动恢复原有系统代理设置（也保留了「仅本地监听、不改系统代理」的高级选项供手动配置 Clash 规则）。 |
| **证书安装方式** | 启动时通过 UAC 管理员弹窗自动安装根证书。 | 首次使用在「连接与设置 → 视频号」点击「安装并信任根证书」，直接调起 macOS 原生钥匙串 / 触控 ID 信任确认框将本地 Root CA 写入登录钥匙串（如在非交互环境则自动打开终端执行 `sudo security add-trusted-cert` 兜底）。 |
| **停止重开后的重连行为** | 注入发生在打开视频号页面的一瞬间；如果窗口关闭、休眠或页面未注入脚本，需在微信里关闭并重新点开「视频号」窗口。 | 与 Windows 机制一致：停止助手再重新启动时，如果视频号子窗口曾被关闭或被 macOS App Nap / WebView 休眠冻结了 JS 定时器，**无需退出整个微信**，只需在 Mac 微信中**关掉并重新点开「视频号」子窗口**即可重新注入并自动连接。 |

---

## 四、开发者从源码自行打包（可选）

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-desktop.txt
bash packaging/build_macos.sh
```

如需同时内置离线语音转写模型，可在打包前指定 `VCA_BUILD_MODELS_DIR=/path/to/asr-models`。
