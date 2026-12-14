# 用一份空盘，做一次可以复查的实验

这里是 **Aster 0.10.0** 的测试快照，不是整机、镜像分发点或完整构建树。只想看页面，去 [浏览器试验台](../browser/README.md)。要对照已经跑过的实测，去 [本版记录](../results/0.10.0/README.md)。

## 准备

1. 从 [0.10.0 发行页](https://github.com/SFGFDSD/Aster/releases/tag/v0.10.0) 取 `Aster-0.10.0-VirtualBox.7z` 和该版校验表。先在可信环境核对整个压缩包，再解压到一个**新**目录。不要把空盘注册、启动、重置 UUID 或挂载。另留一份未动的归档。
2. 用可销毁的 Linux x86-64 测试环境，普通用户，别挂载工作目录、硬盘或私人文件。准备 Python ≥ 3.11、Pillow、QEMU x86 模拟器与 `qemu-img`，媒体试验还要 NumPy 和支持相应解码器的 FFmpeg，读 FLAC 需要 `soundfile` / libsndfile。测试基线是单 CPU TCG，非 KVM。`unshare` 与 `ip` 用于隔离回环实验；没有非特权用户命名空间时跳过这几项，**不要用 sudo 代替**。
3. `cd lab`，以下示例把解出的 `Aster-0.10.0` 放在 `/lab/clean`，输出写到另一个已有、可写并且不在仓库内的 `/lab/scratch`。每项都用**尚不存在**的输出子目录。单项预留数 GB 空间；请不要同时开多台模拟器。主机负载会影响时序和音频。

```sh
I=/lab/clean/Aster-0.10.0/Aster.vdi
O=/lab/scratch
python3 run.py list
python3 run.py verify "$I"
python3 run.py tab "$I" "$O/tab-01"
```

`verify` 对照 `MATCH.sha256` 核对快照中列出的文件，再对照 `docs/IMAGE.sha256` 核对原始 VDI **整文件**。已经用过、修改过或克隆后的盘会被拒绝。哈希只能核对字节，不能认证来源；先确认下载来源。入口启动每项前会复查，结束时还会复核空盘。不会联网取程序或上传结果。**不要拿输入哈希去判定一次成功写入的测试盘**。

## 怎么读实验

| 命令名 | 观察点 | 不要混淆 |
|---|---|---|
| `tab`、`app`、`button` | 同一组 JPEG，普通标签、独立应用、点确认按钮。`Pair.txt` 与 `1-Pair.txt` 要与 [参考清单](../browser/expected/) 的每一字节相同 | 文件选择器亮两行 ≠ 页面读到两份内容 |
| `selection`、`editing` | 桌面原生选区、网页按键和跨应用回贴；窗沿里另走编辑菜单，剪切后核对空框与 `round.txt` | QEMU 内部文字 ≠ 主机共享 |
| `chooser`、`stale`、`guard` | 其他对话框不串线；改动文件、移动、撤销、关闭、换页、取消后不误交 | 目录项不能当普通文件 |
| `window` | 网页 F11、桌面分辨率、贴靠与缩放；看关机后读出的视口记录 | 不是 VirtualBox 外框或主机 DPI |
| `echo` | IndexedDB 提交后关机，再从应用冷启读回 | 刷新页面 ≠ 冷启 |
| `orbit`、`pause` | 内置 16 秒影片；整段虚拟声卡录音与参考音轨核对；暂停前跳另做一次 | 不给出实体听感或音画同步上界 |
| `form`、`mse` | 回环服务器拆两份 JPEG；音视频分段在客体播放 | 不是任意站点上传或在线视频 |
| `downloads`、`permissions` | 隔离站点的下载与权限边界 | 不是安全认证 |

末两行的四项只在新用户及网络命名空间内启动回环。其他入口不需要外网。运行 `run.py` **不等于全部跑过**：它一次只选一项。结果以命令退出码、`actions.log`、`serial.log`、实帧、下载或盘内回读为准。连续播放开启声卡录音，比较器对原捕获采用同一个偏移，两声道都要超过门槛，不能把没过的一次删掉再报百分之百。中断时保留输出并换新目录重做。

```sh
python3 run.py app    "$I" "$O/app-01"
python3 run.py form   "$I" "$O/form-01"
python3 run.py orbit  "$I" "$O/orbit-01"
python3 run.py mse    "$I" "$O/mse-01"
python3 run.py pause  "$I" "$O/pause-01"
python3 tests/orbit_frames.py "$I" "$O/orbit-01/write" "$O/mse-01"
```

## 附带源码的边界

- `tests/`、`examples/` 和列入 `MATCH.sha256` 的依赖，直接取自主仓库 [v0.10.0](https://github.com/SFGFDSD/Aster/tree/v0.10.0)，`run.py` 是这里额外的简便入口。也可在主仓库对应标签根目录执行 `sha256sum -c /path/to/lab/MATCH.sha256`。快照保留相对路径；不是把脚本从工程里删掉了。
- 其余脚本有额外前提。`handbook.py` 要两份发行包，`previous.py` 要按旧版 `echo.py` **专门生成**的合成卷，故障和压力测试要另编内核，SDK 探针要求隔离的 VirtualBox 测试宿主。`pair.py ... web` 要自行合法取得指定文件，**不附第三方网页原件**。`recheck.py` 是旧档案阅读器，不是 0.10.0 的总验收命令。不要批量执行所有 `.py`、不要用测试脚本操作个人盘。
- 打包、源码库存与内核编译需要完整主工程、第三方清单和构建环境，参阅 [构建说明](https://github.com/SFGFDSD/Aster/blob/v0.10.0/docs/BUILD.md)。[VirtualBox 记录单](docs/VBOX.md) 和 [迁移说明](docs/TRANSFER.md) 可离线阅读。真实资料只能用匹配版本的发行工具按手册处理。
- 输出目录可能包含可写测试盘、截图、录音、元数据及文件路径。它们不是应该发布的文件。复现问题只提交经人工检查的最小脱敏结果，禁止提交工作盘、主机配置、个人网页和剪贴板。

## 不启动系统，先看延迟回执的边界

`tests/edit_order.c` 只在宿主本机检查晚到、重复、撤销、被替代和到期的回执，还检查粘贴和普通键不会获得外发资格。搭配的 `apps/edit_order.h` 与本版主工程相同；不访问主机剪贴板，也不启动网页。这不是 VirtualBox 测试。

```sh
D=$(mktemp -d)
cc -std=c11 -Wall -Wextra -Werror tests/edit_order.c -o "$D/order"
"$D/order"
```

## 选字测试：复查同一份起始盘

[本版记录](../results/0.10.0/storage/selection.json) 中有一次 QEMU 进入只读保护、未能打开网页。原用例没有正常关机。我们在保留那份副本后，用同一未启动输入的**新拷贝**做了复查。只能对本版测试程序生成的合成导入盘使用下列步骤：

```sh
python3 run.py selection "$I" "$O/sel"
# 用上一步的 input/，不要使用 work/，更不要用个人磁盘。
python3 tests/selection_replay.py "$O/sel/input" "$O/start-01" --start-only
python3 tests/selection_replay.py "$O/sel/input" "$O/repeat-01"
```

这是一次**方法复现**。你重新导入的盘有自己的时间和 UUID，不会与我们的输入 VDI 整文件相同。脚本要求 `OK`、清单、系统指纹、首代记录和两个合成条目符合预期；每次在另一个新目录中启动副本，不改 `input/`。`--start-only` 只看启动提交、正常关机和读回。省略它才会跑网页选字、便笺、反向选取、地址栏和文件剪贴板，并核对 107 B `drag.txt`。不以重试成功抹掉初次失败。如果遇到读写警告，保留副本和日志后停止，用同一版的[异常处理说明](docs/TRANSFER.md)了解限制。
