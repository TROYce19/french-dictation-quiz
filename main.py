# -*- coding: utf-8 -*-
"""法语单词默写器 —— 液态玻璃 UI 版（WebView2 宿主）"""
import webview
from webapp import HTML


def main():
    webview.create_window(
        "法语单词默写器 · 新大学法语 1（Leçon 1–6）",
        html=HTML,
        width=920,
        height=760,
        min_size=(760, 600),
        background_color="#241847",
    )
    webview.start()


if __name__ == "__main__":
    main()
