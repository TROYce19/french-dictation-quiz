# -*- coding: utf-8 -*-
"""把词汇数据注入 UI 模板，生成 index.html 与可嵌入的 webapp.py。"""
import json
import os

from vocab_data_12 import ENTRIES as E12
from vocab_data_34 import ENTRIES as E34
from vocab_data_56 import ENTRIES as E56
from vocab_cloze import CLOZE

ALL = E12 + E34 + E56


def lesson_of(e):
    return int(e["id"].split("-")[0])


def _is_letter(ch):
    return ch.isalpha() or ch in "œæ"


def find_word_span(text, word):
    tl = text.lower()
    wl = word.lower()
    start = 0
    while True:
        i = tl.find(wl, start)
        if i < 0:
            return None
        before_ok = (i == 0) or (not _is_letter(tl[i - 1]))
        j = i + len(wl)
        after_ok = (j == len(tl)) or (not _is_letter(tl[j]))
        if before_ok and after_ok:
            return (i, j)
        start = i + 1


def build_cloze(e):
    if e["id"] in CLOZE:
        return CLOZE[e["id"]]
    ex = e["ex"][0][0]
    cands = sorted(set(e.get("forms") or [e["fr"]]), key=len, reverse=True)
    for cnd in cands:
        span = find_word_span(ex, cnd)
        if span:
            i, j = span
            return (ex[:i] + "___" + ex[j:], cnd)
    return (ex, e["fr"])


def main():
    entries = []
    for e in ALL:
        d = dict(e)
        d["lesson"] = lesson_of(e)
        d["forms"] = e.get("forms") or None
        cloze = build_cloze(e)
        d["cloze"] = [cloze[0], cloze[1]]
        entries.append(d)

    here = os.path.dirname(os.path.abspath(__file__))
    template = open(os.path.join(here, "ui_template.html"), encoding="utf-8").read()

    json_data = json.dumps(entries, ensure_ascii=False)
    html = template.replace("__DATA__", json_data)

    # 独立 HTML（可在浏览器中直接打开测试）
    with open(os.path.join(here, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    # 可嵌入模块（供 pywebview 打包）
    with open(os.path.join(here, "webapp.py"), "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n# 自动生成，请勿手改\n")
        f.write("HTML = " + json.dumps(html, ensure_ascii=False) + "\n")

    # 数据（供 Node 逻辑自检）
    with open(os.path.join(here, "data.json"), "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False)

    print("entries:", len(entries))
    print("html bytes:", len(html))
    print("written: index.html, webapp.py, data.json")


if __name__ == "__main__":
    main()
