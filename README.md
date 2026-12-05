# 热梗小窗

一个没有边框的桌面小窗，白底黑字，只干一件事：一条一条念热梗。360 条网络热梗、抽象烂梗、游戏梗、动漫梗、谐音梗、打工梗，带一句冷解读。网页版双击 HTML 就能看，Windows 版是免安装 exe。

![界面预览](docs/screenshot.png)

## 下载

- **Windows 免安装版（v2）**：[Release v2.0.0](https://github.com/Cimshy/regeng-xiaochuang/releases/tag/v2.0.0) → `regeng-xiaochuang-v2.0.0.exe`，双击即用，不用装 Python。
- **网页版**：直接打开仓库里的 `热梗小窗.html`。
- **只支持 Windows 10/11（x64）。** exe 是 Windows 可执行文件，macOS、Linux 跑不了；渲染用系统自带的 WebView2，个别精简系统需要单独安装。

## 版本

当前是 v2 极简版，v1 霓虹版完整保留在仓库里，随时可以回看或下载。

| 版本 | 界面 | 内容 | 去哪儿拿 |
| --- | --- | --- | --- |
| **v2.0.0 · 极简版**（当前） | 白底黑字、无动效、可切深色 | 360 条梗，四个顶部标签，设置面板 + JSON 导入导出 | [Release v2.0.0](https://github.com/Cimshy/regeng-xiaochuang/releases/tag/v2.0.0) · [在线版](https://4mmjhrmx836fk.doubao.link/app/app_17k8e31m9gj) |
| v1.0.0 · 霓虹版（存档） | 黑底霓虹、故障切换、3D 悬停 | 394 条梗，4 个入口，含 7 篇成人向短篇故事与抖音热榜快照 | [Release v1.0.0](https://github.com/Cimshy/regeng-xiaochuang/releases/tag/v1.0.0) · [在线版](https://4mmjhrmx836fk.doubao.link/app/app_17kczp5gsa4) · 源码 `versions/热梗小窗-v1-霓虹版.html` |

两版互不影响：v1 的 exe 内嵌的是霓虹版页面，v2 的 exe 内嵌的是极简版页面。

## 内容

- **360 条**，按句子去重，顶栏四个标签：`全部` / `热梗` / `成人区` / `我的梗`。
- `热梗` 是所有非成人条目（336 条）；`成人区` 24 条，是成年人的现实议题——房贷、彩礼、体检单、35 岁、同学会，扎心但不带性描写；`我的梗` 是自己加的，存在本地，不上传。
- 底栏那行小字会显示当前这条属于哪一类（打工、抽象、游戏……），只作标注。

![设置面板](docs/settings.png)

## 操作

| 操作 | 说明 |
| --- | --- |
| 顶栏标签 全部 / 热梗 / 成人区 / 我的梗 | 切换范围；在文字区单击、按方向键都在当前标签内走 |
| 在文字区点一下 | 随机换一条（鼠标停留会显示提示，按下时文字变淡作为反馈） |
| 在文字区双击 | 复制当前梗 |
| `→` / `Space` / 底栏「下一条」 | 下一条 |
| `←` / 底栏「上一条」 | 上一条 |
| `R` / 底栏「随机」 | 随机一条 |
| `C` / 底栏「复制」 | 复制当前梗（句子 + 解读） |
| `Esc` | 先关设置，再按一次隐藏窗口 |
| 右上角齿轮 | 设置：自动切换、主题、成人内容开关、加梗、删梗、导入导出 |
| 右下角拖拽 | 调整窗口大小（桌面版） |

自动轮播默认关闭，可在设置里选 8 / 12 / 20 秒。计时按真实时间戳累加，120Hz、144Hz 屏幕也是准的；鼠标停在文字上、打开设置、窗口切到后台都会暂停。

## 数据

自定义的梗和偏好都存在本机 localStorage（`rg_memes_v2` / `rg_prefs_v2`），不联网、不上传、不发请求。设置里可以导出成 JSON 备份，换机器再导入；导入按句子去重，重复的会跳过并提示条数。

早先版本里的抖音热榜是 2026-12-03 的静态快照，这一版已整体移除，页面上没有任何"实时"数据，也不再声称实时。想看实时榜单请直接打开抖音。

## 文件

```
热梗小窗.html                     v2 极简版页面，双击就能看
versions/热梗小窗-v1-霓虹版.html   v1 存档版本，同样可以直接打开
build/app.py                      pywebview 桌面壳（无边框 + 拖动 + 缩放 + 剪贴板 + 高 DPI）
build/make_icon.py                生成图标
docs/                             截图
```

## 自行打包（可选）

普通用户直接下 Release 里的 exe 就行。要自己改再出包，需要 **Windows** + Python 3.10 及以上 + WebView2 运行时。

```powershell
pip install pywebview pyinstaller
cd build
Copy-Item ..\热梗小窗.html .
python -m PyInstaller --noconfirm --onefile --windowed --name "热梗小窗-v1" `
  --icon icon.ico --add-data "热梗小窗.html;." app.py
```

产物约 12.5 MB，拷到任意 Windows x64 机器直接运行。

## 实现

- 单文件 HTML，内联 CSS/JS，无框架、无后端、无构建步骤，打开就是最终形态。
- 视觉只用白/浅灰底、黑字、灰辅助线；没有渐变、发光、阴影和装饰性动画，颜色切换靠两个 CSS 变量组。
- 全部文本走 `textContent` 渲染，`<...>` 只做高亮解析，不用 `innerHTML` / `eval`。
- 字号随窗口宽度和句子长度自适应，长句自动降低高亮强度，避免整行都是下划线。
- 复制优先走桌面壳的 Win32 剪贴板，其次 `navigator.clipboard`，最后退化到隐藏 textarea。
- 轮播用 `setInterval` 250ms 轮询 + `performance.now()` 差值，单帧封顶 1 秒，切后台回来不会连跳。刻意不用 `requestAnimationFrame`，空闲时几乎不占 CPU。

## 许可

MIT