#!/usr/bin/env python3
"""Small entry points for the pinned Aster 0.10.0 test tree.

No download, upload or run on a personal disk. Network-using exercises require
an isolated Linux network namespace containing only the loopback interface.
"""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import subprocess
import sys

LAB = Path(__file__).resolve().parent
BASE = LAB.parent
EXERCISES = {
    "tab": ("pair", "普通标签，多选和单选"),
    "app": ("pair", "独立应用，多选和单选"),
    "button": ("pair", "用确认按钮而非回车"),
    "selection": ("selection", "网页选字、菜单、便笺与地址栏"),
    "chooser": ("choosers", "选壁纸、导入收藏和打开本地页"),
    "stale": ("pair_changes", "文件移动、撤销、关窗与重新选择"),
    "guard": ("pair_guard", "不应交给网页的选择"),
    "editing": ("window_text", "窗沿编辑菜单、回贴与剪切"),
    "window": ("reflow", "分辨率、网页视口与恢复"),
    "form": ("form", "隔离回环：multipart 双图实收"),
    "echo": ("echo", "IndexedDB 写入，关机后冷启动"),
    "orbit": ("desktop", "本地播放，录音和冷启动"),
    "pause": ("orbit_transport", "本地播放，暂停、前进与恢复"),
    "mse": ("media_source", "隔离回环：分段播放与录音"),
    "downloads": ("downloads", "隔离回环：下载中断与恢复"),
    "permissions": ("identity", "隔离回环：权限与应用边界"),
}
LOCAL = {"form", "mse", "downloads", "permissions"}


def sha(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_tree():
    files = set()
    for line in (LAB / "MATCH.sha256").read_text(encoding="ascii").splitlines():
        h, name = line.split("  ", 1)
        path = LAB / name
        if (not path.is_relative_to(LAB) or path.resolve() != path or name in files
                or not path.is_file() or sha(path) != h):
            raise ValueError(f"实验文件不符：{name}")
        files.add(name)
    if not all(f"tests/{script}.py" in files for script, _ in EXERCISES.values()):
        raise ValueError("实验库清单不完整。")
    if not {"docs/IMAGE.sha256", "docs/SYSTEM.id", "tools/transfer.py"} <= files:
        raise ValueError("缺少基准。")
    print("实验文件与本地记录相符：", len(files), flush=True)


def check_image(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("只读入普通的原版空盘文件。")
    h, name = (LAB / "docs/IMAGE.sha256").read_text().splitlines()[0].split("  ")
    if name != "Aster.vdi" or sha(path) != h:
        raise ValueError("不是 0.10.0 原版未启动 VDI。别用个人盘、克隆盘或快照。")
    return h


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("exercise", choices=["list", "verify", *EXERCISES], nargs="?", default="list")
    ap.add_argument("image", type=Path, nargs="?")
    ap.add_argument("out", type=Path, nargs="?")
    a = ap.parse_args()
    if a.exercise == "list":
        for key, (_, title) in EXERCISES.items():
            print(f"{key:13} {title}")
        print("每次只运行一项。例：python3 run.py tab /lab/clean/Aster.vdi /lab/tab1")
        return
    if not a.image:
        ap.error("请提供 VDI 路径。")
    verify_tree()
    original = check_image(a.image)
    print("原始空盘", original, flush=True)
    if a.exercise == "verify":
        return
    if not a.out or a.out.exists() or a.out.is_symlink() or not a.out.parent.is_dir():
        ap.error("请指定不存在的结果目录，父目录须存在。")
    if not sys.platform.startswith("linux") or not shutil.which("qemu-system-x86_64"):
        ap.error("整机脚本需要隔离的 Linux 环境、QEMU 与文档所列工具。")
    if BASE == a.out.resolve() or BASE in a.out.resolve().parents:
        ap.error("结果目录应在资料仓库之外。")
    prefix = []
    name = a.exercise
    if name in LOCAL:
        if not shutil.which("unshare") or not shutil.which("ip"):
            ap.error("缺少隔离工具；不会退回宿主网络运行。")
        prefix = ["unshare", "-Urn", "sh", "-c", 'ip link set lo up && exec "$@"', "-"]
    script = LAB / "tests" / (EXERCISES[name][0] + ".py")
    cmd = [sys.executable, "-Bu", str(script), str(a.image.resolve()), str(a.out.resolve())]
    if name in ("tab", "app", "button"):
        cmd.extend(["app" if name == "app" else "tab", "--fixtures", str(BASE / "browser")])
        if name == "button":
            cmd.append("--button")
    if name in ("downloads", "permissions", "selection", "orbit", "echo", "mse"):
        cmd += ["--ram", "1064"]
    if name == "orbit":
        cmd.append("--media")
    if name == "mse":
        cmd += ["--pace", "1.12"]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1")
    try:
        subprocess.run(prefix + cmd, check=True, env=env, cwd=LAB)
        if name in ("orbit", "mse"):
            take = (a.out / "write" if name == "orbit" else a.out) / "orbit.wav"
            subprocess.run(
                [sys.executable, "-B", LAB / "tools/orbit_qemu.py", a.image, take],
                check=True, env=env,
            )
    finally:
        if check_image(a.image) != original:
            raise ValueError("输入发生变化。")
    print("命令结束，源盘未变。请读结果目录中的实际截图和日志。")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit("已停止：" + str(exc))
