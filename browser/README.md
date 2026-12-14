# 六个离线浏览器试验

下载仓库 ZIP，**先完整解压**，用浏览器打开 `browser/index.html`。这一步是宿主对照；不要把宿主的结果写进 Aster 的成绩。页面没有远程依赖。想做正式测试请使用未启动的独立整机、合成数据和空下载目录。

| 入口 | 操作 | 观察点 |
|---|---|---|
| [双图](Pair.html) | 先取消，再只选 `图 片/2.jpg` 与 `10.jpg`；单选只选后者 | 依次导出两份清单，回到试验台逐字节比。核对表见下 |
| [窗沿](Window.html) | 拖动主机外框、全屏再退出。窗口内按导出 | 视口、`screen` 与像素比不同；导出尺寸而非你输入的文字 |
| [回声](Input.html) | 两行试贴、增补一行、全选、复制、剪切、拒绝一次粘贴 | 看事件和正文，再到另一端实际粘贴。日志不采集字符；不要用真实资料 |
| [回声笺](IndexedDB.html) | 添加为独立应用，写一条合成短句。等已提交并读回，再 S5 关机 | 重开同一图标，核对编号、UTC 和数据库里的短句。普通标签不代替应用 |
| [灯廊](灯廊/index.html) | 作品目录含脚本、样式、三张图、第二页与辅助文件 | 只授权测试目录。权限、站点存储、导出和相对路径分开看 |
| [一格滚轮](Wheel.html) | 向下拨三格，再向上一格，试 Page Down 和 Home | `wheel` 次数不等于滚动距离，不截获默认滚动；硬件与浏览器可合并事件 |

## 在客体里试

安装 [Aster v0.10.0](https://github.com/SFGFDSD/Aster/releases/tag/v0.10.0) 的 Python 3.11+ 交换工具（解压 `Transfer.zip` 即可）。在 `Transfer` 内执行下面的 PowerShell 示例。**请先核对路径**；`bench` 必须不存在，`clean` 是原版重新解出的未启动整机，不是你的工作盘或快照基盘。`browser` 指本仓库中的整个目录，例中已把它复制到 `D:\AsterLab\browser`。导入前请确认里面只有教学文件。

```powershell
$base = 'D:\AsterLab\clean\Aster.vdi'
$demo = 'D:\AsterLab\browser'
py -3 tools\transfer.py import $base 'D:\AsterLab\bench' $demo --system docs\SYSTEM.id
```

看到 `OK` 后，在 VirtualBox 中**添加新生成**的 `bench\Aster-0.10.0.vbox`。F2 → 收件箱 → `browser`。可直接打开所需 HTML；用试验台跳转时才需要授权同目录。正式双图验收请依 [FOLD.md](https://github.com/SFGFDSD/Aster/blob/v0.10.0/docs/FOLD.md) 单独做一次，只给 `Pair.html` 和三张图，避免把参考清单也放进客体。若站点或文件要求额外权限，停下核对范围；不要从敏感文件夹打开。

## 两张图应收到什么？

`图 片` 中间是一个空格。这里和 `灯廊/图 片` 是完全相同的三个样例。多选只要第 2、3 张，顺序按选择器显示。下面的参考文本每行（包括最后一行）以 LF 结束，UTF-8 无 BOM。Windows 上用 Git 取仓库也请保留原始换行。

```text
mode=many
count=2
2.jpg 11581 ebddba7e
10.jpg 11848 888773b2
```

- [expected/Pair.txt](expected/Pair.txt) 是 **61 B 的参考值**，不是运行结果。[单张 `10.jpg`](expected/1-Pair.txt) 应为 `mode=one`、`count=1`、`10.jpg 11848 888773b2` 共 39 B。选择框关闭或按取消不等于交付了文件。
- `records/tab` 和 `records/app` 是 **0.9.0-dev.2 的旧回执**。旧版的 `Pair.txt` 也是 39 B，但其中写着 `mode=many`，并且只有 `2.jpg`；`1-Pair.txt` 才是有意的单选。这个反例说明长度不能代替内容。
- 正式的 0.10.0 实收数据另存于 [0.10.0 实测记录](../results/0.10.0/)。`Pair.html` 读取网页 `FileList` 并自行计算 CRC32，不会把照片发给服务器。测试真实的 HTTP multipart 另用 [form.py](../lab/tests/form.py)，只在隔离回环内运行。
- 未改样例、空目录和有效选择是比较前提。不要把可编辑的站点、文本截图、相同的数目或同长度的其他文件当成验收。

共享纯文字默认关闭。只在隔离测试机上双向开启，试完关闭两端；不使用密码、验证码和剪贴板历史。网页有自己的取消策略，收到 `paste` 事件也未必插入内容。
