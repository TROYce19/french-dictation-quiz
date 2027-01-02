# 法语单词默写器

《新大学法语 1（第三版）》Leçon 1–6 期末复习词汇的默写练习工具，收录 **301 词**。

## ✨ 功能

- **三种练习模式**：中译法 · 法译中 · 句子填空（考察动词变位与形容词性数配合）
- **答对直接过**，答错自动展示释义、例句与语法笔记（性数变化、变位等）
- **错题循环**（可选）：开启后本局做错的题会在后面重复出现，直到全部答对才结束
- **错题本**：每道题做错后可选择「＋ 加入错题本」，随时查看并针对性练习
- **练习记录**：自动保存最艰难的 N 次练习（默认 3 次，可在设置中调整），可查看每次的错题并针对性练习
- 每题可随时「💡 查看释义」
- **日间 / 夜间**双主题，一键切换
- **回车键**：答题时提交，答题后直接进入下一题
- 匹配容错：法语输入不区分重音（`ecole`/`école` 均正确）、可带或不带冠词（`école`/`l'école`/`une école` 均接受）

## 🚀 使用

**方式一：直接运行 exe（推荐）**

下载 [`法语单词默写器.exe`](./法语单词默写器.exe) 双击运行即可。
系统要求：Windows 10 / 11，需安装 Microsoft Edge WebView2 运行时（Edge 自带）。

**方式二：浏览器打开**

直接用浏览器打开 [`index.html`](./index.html)，功能一致，无需安装。
（注意：错题本 / 练习记录等数据保存在浏览器 localStorage 中。）

## 🖼 界面

| 日间模式 | 夜间模式 |
|:---:|:---:|
| ![日间模式](screenshots/light.png) | ![夜间模式](screenshots/dark.png) |

## 🔧 从源码构建 exe

```bash
pip install pywebview pyinstaller
python build_html.py
pyinstaller --onefile --windowed --name french_quiz main.py \
  --collect-all webview --collect-all pythonnet \
  --collect-all clr_loader --collect-all proxy_tools --collect-all bottle
```

## 📁 文件结构

| 文件 | 说明 |
|------|------|
| `法语单词默写器.exe` | 打包好的 Windows 程序 |
| `index.html` | 可直接在浏览器运行的独立网页版 |
| `main.py` | WebView2 宿主（封装 HTML 为桌面窗口） |
| `ui_template.html` | 界面模板（HTML/CSS/JS，日间/夜间双主题，含全部功能逻辑） |
| `build_html.py` | 把词库注入模板，生成 index.html / webapp.py |
| `webapp.py` | 生成结果：嵌入 HTML 的 Python 模块（供 main.py 打包） |
| `vocab_data_12/34/56.py` | 词库（Leçon 1–2 / 3–4 / 5–6），含释义、例句、语法笔记 |
| `vocab_cloze.py` | 句子填空的显式挖空数据 |
| `quiz_app.py` | tkinter 备选版本（无需 WebView2） |

## 📚 词库来源

《新大学法语 1（第三版）》Leçon 1–6 期末复习讲义「词汇总表」，共 301 词：

| Leçon | 主题 | 词数 |
|:---:|:---|:---:|
| 1 | 问候与介绍 | 41 |
| 2 | 邀请与询问时间 | 37 |
| 3 | 问路 | 43 |
| 4 | 征求意见 | 42 |
| 5 | 家庭 | 51 |
| 6 | 季节与天气 | 87 |
