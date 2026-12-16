# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Windows and macOS desktop builds."""
import os
import runpy
import subprocess
import sys
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).resolve().parent
WEBAPP = ROOT / "webapp"
IS_MAC = sys.platform == "darwin"
ICON = ROOT / "packaging" / "icon.ico"
binaries = []

datas = [
    (str(WEBAPP / "workspace.html"), "webapp"),
    (str(WEBAPP / "workspace.css"), "webapp"),
    (str(WEBAPP / "design.css"), "webapp"),
    (str(WEBAPP / "design.js"), "webapp"),
    (str(WEBAPP / "collector.css"), "webapp"),
    (str(WEBAPP / "integration.js"), "webapp"),
    (str(WEBAPP / "motion.js"), "webapp"),
    (str(WEBAPP / "brand.svg"), "webapp"),
    (str(WEBAPP / "asr_daemon.mjs"), "webapp"),
    (str(WEBAPP / "config.example.json"), "webapp"),
    (str(WEBAPP / "js"), "webapp/js"),
    (str(WEBAPP / "wx_helper_assets"), "webapp/wx_helper_assets"),
    (str(ROOT / "scripts"), "scripts"),
    (str(ROOT / "references"), "references"),
    (str(ROOT / "LICENSE"), "."),
    (str(ROOT / "THIRD_PARTY_LICENSES.md"), "."),
]
if IS_MAC:
    APP_VERSION = runpy.run_path(str(WEBAPP / "app_meta.py"))["APP_VERSION"]
    ICON = Path(workpath) / "VideoHot.icns"
    icon_source = runpy.run_path(str(ROOT / "packaging" / "make_icon.py"))
    icon_source["render_icon"](512).save(ICON)

    node = Path(subprocess.check_output(["node", "-p", "process.execPath"], text=True).strip())
    binaries.append((str(node), "runtime/node"))
    node_license = node.parent.parent / "LICENSE"
    if node_license.is_file():
        datas.append((str(node_license), "runtime/node"))

    local_asr = ROOT / "tools" / "local-asr"
    datas.append((str(local_asr / "package.json"), "runtime/local-asr"))
    modules = local_asr / "node_modules"
    if not (modules / "sherpa-onnx-node").is_dir():
        raise SystemExit("Run npm ci --prefix tools/local-asr before building.")
    for package in modules.iterdir():
        if not package.name.startswith("."):
            datas.append((str(package), f"runtime/local-asr/node_modules/{package.name}"))

    if models_dir := os.environ.get("VCA_BUILD_MODELS_DIR"):
        datas.append((str(Path(models_dir).expanduser().resolve()), "runtime/models"))
else:
    datas.append((str(WEBAPP / "start_wx_channel.ps1"), "webapp"))
if not IS_MAC and ICON.is_file():
    datas.append((str(ICON), "packaging"))

platform_packages = () if IS_MAC else ("pythonnet", "clr_loader")
for pkg in ("webview", "f2", "playwright", "yt_dlp_ejs", *platform_packages):
    try:
        datas += collect_data_files(pkg)
    except Exception:
        pass

hiddenimports = [
    "app_meta",
    "app_paths",
    "server",
    "accounts",
    "analytics",
    "asr_worker",
    "channels_intel",
    "commerce_ai",
    "douyin_browser",
    "douyin_fetch",
    "env_setup",
    "job_runner",
    "library_assets",
    "library_db",
    "llm",
    "local_asr",
    "media_store",
    "notes",
    "radar_scheduler",
    "sync_policy",
    "transcripts",
    "updater",
    "macos_app",
    "wx_helper_macos",
    "vca_batch",
    "mcp_server",
    "providers",
    "providers.base",
    "providers.channels",
    "providers.douyin",
    "bottle",
    "proxy_tools",
    "pysrt",
]
if IS_MAC:
    hiddenimports.append("webview.platforms.cocoa")
else:
    hiddenimports += [
        "pystray._win32", "webview.platforms.edgechromium", "webview.platforms.winforms",
        "clr", "pythonnet", "clr_loader",
    ]

for pkg in ("yt_dlp", "yt_dlp_ejs", "f2", "playwright", *platform_packages):
    try:
        hiddenimports += collect_submodules(pkg)
    except Exception:
        pass

a = Analysis(
    [str(ROOT / "desktop_app.py")],
    pathex=[str(ROOT), str(WEBAPP)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter", "matplotlib", "scipy", "pandas", "pytest",
        "torch", "torchvision", "torchaudio", "funasr", "modelscope",
        "whisper", "tensorflow", "onnxruntime", "IPython", "jupyter", "notebook",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="VideoHot",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=True,
    icon=str(ICON) if ICON.is_file() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="VideoHot",
)

if IS_MAC:
    app = BUNDLE(
        coll,
        name="VideoHot.app",
        icon=str(ICON),
        bundle_identifier="io.github.konlu.VideoHot",
        version=APP_VERSION,
        info_plist={"NSHighResolutionCapable": True},
    )
