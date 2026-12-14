# 0.10.0 · 实测样本

[完整方法和边界](https://github.com/SFGFDSD/Aster/blob/v0.10.0/docs/RESULTS.md)　·　[测试快照](../../lab/)　·　[自己动手](../../lab/README.md)　·　[校验表](SHA256SUMS)

**只核对文件**：完整解压本仓库，在根目录执行 `python3 tools/review.py`。需要 Python 3.11+、Pillow；不启动机器。**重算录音**：另装 numpy、soundfile、libsndfile 和 FFmpeg，再加 `--image /lab/clean/Aster.vdi`。只接受新解压的原版空盘。对照记录里的失败是故意保留的，复算也应当失败。不要把末行的「检查完成」解释成每项都通过。

本次整机来自 [Aster-0.10.0-VirtualBox.7z](https://github.com/SFGFDSD/Aster/releases/download/v0.10.0/Aster-0.10.0-VirtualBox.7z)，压缩包 SHA-256 为 `ee04bd8523222774480f72b1d45c39adf67f0cfbab1ff1cccedda372695199c4`。空盘 SHA-256 为 `c2c24c74e22cc8052d4d55c5f4e5408751d2f024ffac367924ddc1a624f74d77`，系统固定区为 `9f9952c3e58b92fbc0fea00e125e1df0937be84f113f128869eb06813e9ebca3`。早期失败记录和旧版本另标。主机日志只摘取合成试验字段；不提供工作盘或未审查的完整日志。

## 窗口是变大了，还是被拉伸了？

[![拖到全屏的 Aster 画面](../../covers/aurora.webp)](display/03.png)

[起点](display/01.png) → [1537 × 873](display/02.png) → [2560 × 1440](display/03.png) → 回到 1537 × 873 → [1920 × 1080](display/04.png) → [1280 × 800](display/05.png)。进出全屏用右 Ctrl+F，外框用 Qt 窗口实拖，不是脚本指定目标分辨率。[session.json](display/session.json) 的三条序列分别来自前端试验的 SDK 读回、客体扫描输出、桌面记录。SDK 是读数工具，不是设置手段。

[坐标与建议尺寸](display/geometry.json) 另记了鼠标、窗口外框和客体收到的尺寸建议。`window_xywh` 是主机窗口的 x、y、宽、高，**包括**工具栏。窗口模式下，主机坐标减去 `(58,111)` 得到客体坐标，8 次点击逐一核对。拖到 1920 × 1080 的途中，主机还建议过 1856 × 1045；它没有成为实际显示模式。`sdk_ms` 是主机相对计时换算成毫秒的采样时点，不是帧耗时。

[默认关闭时的便笺](display/06.png) → [启用](display/07.png) → [便笺两行](display/08.png) → [多写一行](display/09.png) → [断开](display/10.png) → [断开后](display/11.png) → [再启用](display/12.png) → [重连后](display/14.png) → [最后断开](display/15.png)。便笺与主机两处都要核。Linux VirtualBox 7.2.22 r175245、IEM、992 MiB、Null；没有在 Windows 或 2 GiB 硬件虚拟化环境启动。未使用真实剪贴板资料。

在**另一套 QEMU 试验**中，网页 F11 的 [全屏帧](display/qemu-full.png) 和 [不同宽度下的贴靠](display/qemu-split.png) 说明了视口与屏幕的区别。[页面导出的文本](display/Viewport.txt) 每行左侧是视口，右侧是屏幕，都是页面自己的读数。这不是靠 VirtualBox 拖动得出的那组数据。

## 剪切后，主机真的更新了吗？

在隔离的 VirtualBox X11 环境，另从空盘只导入本版 `Window.html`，不使用网络页面。按键来自宿主，未向网页注入脚本。以下三次均是 IEM，未调整虚拟时钟，均正常关机。

| 操作及其版本 | 主机与页面实际结果 |
|---|---|
| 开发构建，向已自动聚焦的框又点一下 | 两行出现时，光标在第一行末。新增的 `a20` 插在了第二行，复制回到主机的也是这个行序。总数仍是 28 B，按长度判断会误报。换掉主机原文再剪切，框清空，主机却没更新。**未通过**。[反例](https://github.com/SFGFDSD/Aster-Workshop/tree/main/results/0.10.0/text/earlier) |
| 同一开发构建，只用自动焦点 | 粘贴后按 Ctrl+End，确认第二行末的光标，再回车输入，等到三行和选区都可见。复制顺序正确。换掉主机原文再剪切，36 次宿主采样仍然是替换词，未留剪切后空框帧。**仍未通过**。[修改前](https://github.com/SFGFDSD/Aster-Workshop/tree/main/results/0.10.0/text/before-fix) |
| **交付构建**，沿用上一行的按键、程序、页面和判据 | 先复制，主机逐字收到三行。主机再复制 `Clipboard anchor` 并确认替换成功。回网页剪切，主机**再次**逐字收到目标三行，输入框也与粘贴前的空框一致。**这条操作通过**。[接收记录](https://github.com/SFGFDSD/Aster-Workshop/blob/main/results/0.10.0/text/session.json) |

本次记录从按键到首个符合条件的采样，粘贴可见约 87.1 秒，复制在主机读回约 4.6 秒，剪切在主机读回约 48.6 秒，剪切后画面清空约 73.4 秒。使用宿主相对单调时间，包含排队和采样间隔，既非精确延迟，也非性能上限。**界面与剪贴板不是同时更新的。** 串口记录过一次延迟应答。新逻辑在输入等待到期时不自动发送文字；只接受同一次复制或剪切、同一前台页的有效答复，受新操作、宿主变化及截止时间约束。没有用这次键盘复验代替重点击路径或所有网站的验证。

本版实帧：[聚焦](text/focus.png) → [粘贴](text/paste.png) → [核对末行光标](text/end.png) → [新增第三行](text/typed.png) → [选中](text/selection.png) → [复制](text/copied.png) → [剪切清空](text/cut.png)。对照 [按键、采样与宿主读回时点](text/keyboard.json)。早期反例和交付盘各自的 `fixed` 是固定区摘要；两次早期试验用的是同一份导入盘，交付构建的导入盘不同，三者的测试页字节一致。

另用 **QEMU，不连宿主剪贴板**，检查同一页右键编辑命令。[粘贴](text/local-paste.png)、[复制](text/local-copy.png)、[剪切](text/local-cut.png) 与最终 [便笺](text/local-readback.png) 各自留帧。[关机读出的文本](text/round.txt) 恰为 57 B，两个 28 B 片段由一个 LF 分隔。

## 两张图：向页面和接收端分别问一次

| 触发方式 | 页面申请多张 | 单张对照 |
|---|---|---|
| 普通标签，回车 | [61 B](browser/tab/Pair.txt) · [画面](browser/tab/receipt.png) | [39 B](browser/tab/1-Pair.txt) |
| 独立应用，回车 | [61 B](browser/app/Pair.txt) · [画面](browser/app/receipt.png) | [39 B](browser/app/1-Pair.txt) |
| 普通标签，按钮 | [61 B](browser/tab-button/Pair.txt) | [39 B](browser/tab-button/1-Pair.txt) |
| 独立应用，按钮 | [61 B](browser/app-button/Pair.txt) | [39 B](browser/app-button/1-Pair.txt) |

查看 [输入 JPEG](../../browser/图%20片/)、[普通标签确认前](browser/tab/selected.png)、[独立应用单张结果](browser/app/control.png)。旧版 [漏交一份](../../browser/records/tab/Pair.txt) 与新版单选对照同为 39 B，`mode` 和文件名却不同。文件选择测试不联网，读的是 WebKit 真正交给网页的文件。另一次 [回环服务器的接收表](browser/received.json) 和 [回传结果](browser/server.png) 属于 HTTP 用例，取消时零 POST，确认后收齐两份 JPEG。正文 23,746 B 包含表单边界和头，不能只加两个文件的长度。

## 导入盘启动异常和复查

**一次只读保护，不算通过。** QEMU TCG、1064 MiB，`selection.py` 第一次使用的合成导入盘只含 `Inbox` 与 866 B 的 `select.html`。串口先记录恢复第 1 代，接着是 `Prism locked read-only after IO or checksum error`，没有正常的第 2 代提交。桌面起来了，但测试页未能打开；测试器等待超时后终止 QEMU，**不是 S5**。不是事先安排的损坏注入。

- 在这一份停机副本上，`qemu-img check` 没有报告容器错误，Prism 离线检查读出原有两项。停机 VDI 与导入后、开机前的输入盘 SHA-256 相同，另用逐字节比较确认相等。没有在这张盘上重启或修复。
- 在同一输入的**新副本**重放：6 次只查启动提交、正常关机和读回；2 次运行完整选字用例。另从交付空盘重新导入，独立运行 1 次原版 `selection.py`。这 9 次都正常关机，3 次完整操作各自读回完全相符的 107 B `drag.txt`。短测不能替代选字验证。[输入指纹和复测表](https://github.com/SFGFDSD/Aster-Workshop/blob/main/results/0.10.0/storage/selection.json) · [复测脚本](https://github.com/SFGFDSD/Aster/blob/v0.10.0/tests/selection_replay.py)
- **没有确定触发原因，也不能说故障已经修好。** 不据此估算故障率。使用时若出现只读或存储警告，不要把空列表当成文件已删除。停止写入，保存原机、快照和关联介质，按 [异常处理](https://github.com/SFGFDSD/Aster/blob/v0.10.0/docs/TRANSFER.md) 在完整副本上检查。不要拿真实资料做复测。

## 旧机保存 → 关机 → 新机仍能读到

| 来源 | 写入前 | 保存并读出 | 旧机冷启 | 迁入新机 |
|---|---|---|---|---|
| dev.1 | [前](storage/dev1-before.png) | [写](storage/dev1-write.png) | [冷](storage/dev1-cold.png) | [新](storage/dev1-upgrade.png) |
| dev.2 | [前](storage/dev2-before.png) | [写](storage/dev2-write.png) | [冷](storage/dev2-cold.png) | [新](storage/dev2-upgrade.png) |

取 1280 × 800 客体画面中 `(301,413)` 到 `(1025,546)` 的矩形，右、下边界不含。区域是 **IndexedDB 读回区**而非输入框。预期每行的第一幅与其后不同，后三幅 RGB 逐像素相同。图像不证明整个存储格式兼容；迁移脚本还检查另一份新盘内的逻辑文件、时间和对象身份。

## 回退和文件操作

- **0.8 → 0.10.0，再回 0.8**：从两份合成文档开始。先看[新机读到的 two.txt](storage/from08.png)，再看[保留的 0.8 卷中的同一份内容](storage/back08.png)。[两份文件与盘的摘要](storage/rollback08.json) 中，旧机在迁移前、迁移输入和回去启动后的整盘 SHA-256 相同。0.8 关机按界面和 QEMU 正常退出核对，没有本版的 S5 串口标志。
- **复制而不移动**：[两边的灯廊目录](storage/copied.png) 各有 14 项，比较了字节、时间和新旧对象身份。满 4096 项的另一个试验中，[未保存确认](storage/unsaved.png) 不能自动替用户放弃内容；取消与明确放弃分开检查。
- **同一页不等于同一份存储**：上手流程中，旧会话完全关机后，重新打开[独立应用 Beacon](storage/beacon.png) 读到 `FoldJS`，在[普通标签](storage/ordinary-tab.png) 中则未读到此值。以上都是合成练习，不是私人桌面。

## 短片：好帧和好声音是不同的要求

[捕获表](audio/captures.json) 中的 `development` 为更早的改动前录音，`release` 为本批解包副本。`desk` 为本地播放器，`dual` 为隔离回环分段播放。FLAC 是从合成片虚拟声卡 WAV 无损转换的完整音频，包括空白。44,100 Hz、双声道、S16。只拟合一个整数偏移；要求全重叠大于 15 秒，两个声道的归一化点积**分别**大于 0.99。

| 环境与片源 | 重叠秒 | 左 | 右 | 最长内部双零帧数 | 结果 |
|---|---:|---:|---:|---:|---|
| [开发对照 · 本地](audio/before-desk.flac) | 15.991 | 0.595102841 | 0.607416760 | 581 | **未过** |
| [本批 · 本地 1](audio/desk-1.flac) | 15.979 | 0.999913385 | 0.999918686 | 29 | 通过 |
| [本批 · 分段 1](audio/dual-1.flac) | 16.000 | 0.999999830 | 0.999999841 | 29 | 通过 |
| [本批 · 本地 2](audio/desk-2.flac) | 15.979 | 0.999913385 | 0.999918686 | 29 | 通过 |
| [本批 · 分段 2](audio/dual-2.flac) | 16.000 | 0.999999830 | 0.999999841 | 29 | 通过 |

开发对照曾出现内部双声道全零的短段，整段得分也未达标。改为空闲起播预填多段、短音设截止时间。单独的节奏与启停测试记录到预期的五段音，连续播放的画面近邻按顺序前进。两轮的整份 PCM 摘要不同，相同路径在重叠区的得分相同。表中的双零只计第一和最后一个非零采样帧之间两声道同时为零的最长连续帧数；零样本并不自动意味着故障。

另一路测试在暂停时两次采到 4.154 和 4.154 秒，按键盘右方向键前跳后为 6.154 秒，继续播放到 16 秒。暂停、再采样、跳转三张图的近邻帧索引分别为 79、79、110（从 0 开始）。这次试验的完整录音中，暂停处有 341,268 帧（约 7.739 秒）双声道零值，前后都检测到信号。几个观测不共用时钟，不能用作同步误差上限。

[暂停](audio/held.png) · [再次采样](audio/held-again.png) · [前跳](audio/seek.png) · [恢复](audio/resumed.png) · [另一次录音](audio/transport.flac) · [独立时间表](audio/transport.json)。有意暂停、跳转的录音不拿来算上方连续播放的相关值。画面依据与片内解码帧的灰度平均绝对差找近邻；客体时间、主机抓帧和录音采样点不共用一只时钟。不能据此推断口型、特定视频的噪声或真实扬声器听感。

## 怎样计数

逐盘核过 **70** 份完整客体读回，其中 **64** 份是本版，另 6 份来自旧机对照或迁移来源。66 份有正常 S5 标志（本版 62 份）。其余四份是两次 0.8 旧机记录、一次刻意中断的草稿恢复用例，以及**一次启动后只读、被测试器终止的失败**。停机后的离线读盘未报告错误；这并不否定运行时的异常。按盘计，包含只测启动的副本和复查，不是通过率。

[逐次磁盘核对表](runs.json) 只统计列出的系统盘读回。`normal_s5_marker` 是串口中是否有本版的正常 S5 标志，不是测试最终结论。`entries` 是个人区记录数，不是用户文件字节数。带 `context` 的行请按具体情形阅读。专用内核测试、开发构建的失败对照和这里的离线校验不叠加入这个数字。
