# VideoHot (macOS 版)

## 1. 关于本仓库

本仓库是 **[VideoHot](https://github.com/konlu/VideoHot)** 的 **macOS 适配版本**（支持 Apple Silicon / Intel Mac，含原生 `WKWebView` 桌面壳与内置 macOS 微信视频号连接助手）。

- 原仓库地址（Windows 原版）：<https://github.com/konlu/VideoHot>

---

## 2. macOS 与 Windows 在视频号监听机制上的区别

| 维度 | Windows 原版 | macOS 适配版 |
|---|---|---|
| **底层助手实现** | 内置第三方 Go + SunnyNet 编译的 `wx_channel.exe`，通过 Windows 系统代理与根证书（`SunnyRoot.cer`）拦截视频号流量。 | 由于 `wx_channel` / SunnyNet 官方未提供 macOS 可执行版本，本仓库在 `webapp/wx_helper_macos.py` 中用纯 Python 内置了完全兼容 `wx_channel v5.7.9` 协议的本地助手（含定向 HTTPS MITM 代理、WebSocket Hub、前端桥接脚本注入及 ISAAC64 视频解密）。 |
| **为什么不能只监听微信单进程？** | — | macOS 启用了 **SIP（系统完整性保护）** 与微信客户端的 **Hardened Runtime** 强签名加固，普通桌面应用无法像 Windows 底层驱动那样直接劫持单个 `WeChat` 进程的 socket 流量（除非使用需 Apple 开发者审批的 `Network Extension` 系统扩展）。因此 macOS 端同样基于本地代理 + 根证书信任实现。 |
| **系统代理接管与防断网策略** | 随应用自动启动并托管本地代理，一般常驻后台。 | 仅对当前活跃网卡生效，并采用**智能自适应模式**：<br>1. **未开第三方代理的普通用户**：自动启用 **PAC 定向分流**（`http://127.0.0.1:2025/proxy.pac`），仅拦截 `channels.weixin.qq.com` 与 `res.wx.qq.com`，其余 99.9% 的流量直连（`DIRECT`），不经过助手。<br>2. **正在使用 Clash / Shadowrocket / V2Ray 等代理的用户**：启动时自动检测原上游代理（如 `127.0.0.1:7897`），所有非视频号流量透明**级联转发回原代理**；若中途关闭原代理会自动回退直连，避免断网。<br>3. **退出自动还原**：停止助手或退出 `VideoHot.app` 时自动恢复原有系统代理设置（也保留了「仅本地监听、不改系统代理」的高级选项供手动配置 Clash 规则）。 |
| **证书安装方式** | 启动时通过 UAC 管理员弹窗自动安装根证书。 | 首次使用在「连接与设置 → 视频号」点击「安装并信任根证书」，直接调起 macOS 原生钥匙串 / 触控 ID 信任确认框将本地 Root CA 写入登录钥匙串（如在非交互环境则自动打开终端执行 `sudo security add-trusted-cert` 兜底）。 |
| **停止重开后的重连行为** | 注入发生在打开视频号页面的一瞬间；如果窗口关闭、休眠或页面未注入脚本，需在微信里关闭并重新点开「视频号」窗口。 | 与 Windows 机制一致：停止助手再重新启动时，如果视频号子窗口曾被关闭或被 macOS App Nap / WebView 休眠冻结了 JS 定时器，**无需退出整个微信**，只需在 Mac 微信中**关掉并重新点开「视频号」子窗口**即可重新注入并自动连接。 |
