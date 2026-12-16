# VideoHot (Unofficial macOS Adaptation)

> **Disclaimer**: This repository is an **unofficial community macOS adaptation**. **The maintainer of this repository is NOT the original author.**
> All original product design and core codebase credits belong to **[konlu](https://github.com/konlu)**:
> - Original repository (Windows): <https://github.com/konlu/VideoHot>

---

## 1. Quick Download (No Setup Required)

No Python, Node.js, or developer setup needed — download the prebuilt macOS app and launch it directly:

1. Go to the **[Releases page](https://github.com/cbcbwacb/VideoHot-macOS/releases/latest)** and download `VideoHot-v1.0.9-macos-arm64.dmg` (recommended: open and drag `VideoHot.app` into `Applications`) or the `.zip` archive (for Apple Silicon M1/M2/M3/M4 Macs; bundles offline SenseVoice + Silero VAD ASR models and the built-in macOS WeChat Channels helper).
2. Double-click `VideoHot.app` to launch. Clicking the red close button or pressing `⌘W` **hides the window to the Dock while keeping background tasks running**; click the Dock icon to restore, or press `⌘Q` to quit cleanly and restore system proxy settings.
3. **If macOS warns that the app is "damaged" or from an "unidentified developer"** (because it is not notarized with a paid Apple Developer ID), run this command in Terminal and launch it again:
   ```bash
   xattr -cr /path/to/VideoHot.app
   ```
   (You can drag `VideoHot.app` into the Terminal window to fill in its path automatically.)

---

## 2. Quick Start Guide

### Connect WeChat Channels (3 Steps)

1. Open `VideoHot.app` and navigate to **Settings → WeChat Channels (连接与设置 → 视频号)**.
2. **First-time setup**: Click **1. Install & Trust Root CA (安装并信任根证书)** and approve the macOS Keychain / Touch ID prompt (only needed once; status will change to trusted).
   - If macOS blocks GUI trust changes in a non-interactive context, the app automatically opens Terminal with the `sudo security add-trusted-cert ...` command so you can approve it with your password.
3. Click **2. Start Channels Helper (启动视频号助手)**, then open **WeChat for Mac** and open the **Channels (视频号)** window:
   - If the Channels window was already open before starting the helper, **close and reopen the Channels sub-window** (no need to quit or re-login to WeChat itself).
   - Once it shows connected, you can search Channels accounts, sync video lists, download & decrypt videos, and run local offline transcription/analysis.

> **Restoring system proxy after an unexpected crash**: Click **Stop Helper & Restore Proxy** in Settings, or disable the local port `2025` / Auto Proxy Configuration in **System Settings → Network → Wi-Fi → Details → Proxies**.

### Connect Douyin & LLM (Optional)

- **Douyin**: Follow the built-in 4-step guide in **Settings → Douyin** to copy your logged-in `douyin.com` request `Cookie` from browser DevTools (`Cmd + Option + I` → Network → Fetch/XHR).
- **LLM Analysis**: Configure your provider (e.g., DeepSeek / OpenAI), model, and API key in **Settings → Analysis Model** (stored locally only). Offline speech-to-text transcription works without an API key.
- **Obsidian Vault**: Optionally point **Settings → Vault** to your local Obsidian folder to auto-archive generated notes.

---

## 3. macOS vs. Windows: WeChat Channels Monitoring Differences

| Aspect | Windows Original ([konlu/VideoHot](https://github.com/konlu/VideoHot)) | macOS Adaptation (This Repo) |
|---|---|---|
| **Underlying Helper** | Bundles the third-party Go + SunnyNet binary `wx_channel.exe`, intercepting Channels traffic via Windows system proxy and `SunnyRoot.cer`. | Because `wx_channel` / SunnyNet does not ship a macOS binary, this repo implements a pure-Python helper in `webapp/wx_helper_macos.py` that is protocol-compatible with `wx_channel v5.7.9` (selective HTTPS MITM proxy, WebSocket Hub, bridge script injection, and ISAAC64 video decryption). |
| **Why Not Per-Process Interception?** | — | macOS enforces **SIP (System Integrity Protection)** and WeChat's **Hardened Runtime**, preventing ordinary desktop apps from injecting into or transparently hijacking a single `WeChat` process's sockets (doing so requires an Apple-approved `Network Extension`). Therefore macOS also relies on a local proxy + trusted Root CA. |
| **Proxy Management & Anti-Disconnect** | Auto-starts and manages the local Windows proxy in the background. | Only touches the single active network interface and uses **Smart Auto Mode**:<br>1. **Users without a third-party proxy**: Automatically uses **PAC selective routing** (`http://127.0.0.1:2025/proxy.pac`) so only `channels.weixin.qq.com` and `res.wx.qq.com` hit the helper while 99.9% of traffic goes `DIRECT`.<br>2. **Users running Clash / Shadowrocket / V2Ray**: Automatically detects the existing upstream proxy (e.g., `127.0.0.1:7897`) and transparently **chains** all non-Channels traffic through it, falling back to direct connections if the upstream proxy is turned off.<br>3. **Auto-restore on exit**: Stopping the helper or quitting `VideoHot.app` restores the previous proxy settings (an advanced manual local-listen mode is also available for custom Clash rules). |
| **Root CA Installation** | Installed automatically via Windows UAC elevation on first run. | Installed on demand via macOS native Keychain / Touch ID trust prompt into the user login keychain (with an automatic Terminal `sudo` fallback if needed). |
| **Reconnecting After Stop/Restart** | Script injection happens when the Channels page loads; if the window was closed or suspended, reopen the Channels window in WeChat. | Same mechanism as Windows: if you stop and restart the helper while the Channels window was closed or suspended by macOS App Nap, **no need to restart WeChat** — simply **close and reopen the Channels sub-window** inside WeChat. |

---

## 4. Building from Source (Optional)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-desktop.txt
bash packaging/build_macos.sh
```

Set `VCA_BUILD_MODELS_DIR=/path/to/asr-models` before building to bundle offline ASR models.
