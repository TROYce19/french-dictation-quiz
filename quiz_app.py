# -*- coding: utf-8 -*-
"""法语单词默写器 —— 新大学法语 1（第三版）Leçon 1–6 期末词汇
模式：中译法 / 法译中 / 句子填空
规则：答对直接过（可设置是否显示释义）；答错自动展示释义、例句与语法笔记（性数变化、变位等）。
"""
import tkinter as tk
from tkinter import ttk
import random
import re
import unicodedata

from vocab_data_12 import ENTRIES as E12
from vocab_data_34 import ENTRIES as E34
from vocab_data_56 import ENTRIES as E56
from vocab_cloze import CLOZE

ALL_ENTRIES = E12 + E34 + E56
LESSON_NAMES = {
    1: "Leçon 1 · 问候与介绍",
    2: "Leçon 2 · 邀请与询问时间",
    3: "Leçon 3 · 问路",
    4: "Leçon 4 · 征求意见",
    5: "Leçon 5 · 家庭",
    6: "Leçon 6 · 季节与天气",
}

# ---------------- 文本处理 ----------------
_ACCENT_MAP = str.maketrans("àâäéèêëîïôöùûüçÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ",
                            "aaaeeeeiioouuucAAAEEEEIIOOUUUC")


def strip_accents(s):
    s = s.replace("œ", "oe").replace("Œ", "oe").replace("æ", "ae").replace("Æ", "ae")
    return s.translate(_ACCENT_MAP)


def normalize_fr(s):
    """法文匹配归一化：去重音、去冠词、去标点与撇号。"""
    s = s.lower().strip()
    s = strip_accents(s)
    # 去掉句首冠词（仅当后面跟空格或撇号，避免误删“là”等）
    s = re.sub(r"^(le|la|les|un|une|des)[\s']+", "", s)
    s = re.sub(r"^l'", "", s)
    # 去掉撇号
    s = s.replace("'", "").replace("’", "").replace("`", "")
    # 去掉首尾标点
    s = re.sub(r"^[.,!?;:…\s]+", "", s)
    s = re.sub(r"[.,!?;:…\s]+$", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def normalize_zh(s):
    s = s.strip()
    s = re.sub(r"[\s，。、；：？！,…·\.!?;:()（）…]+", "", s)
    return s


def zh_alternatives(zh):
    """把释义拆成多个可接受答案。"""
    parts = re.split(r"[，,；;、/]", zh)
    parts = [normalize_zh(p) for p in parts if normalize_zh(p)]
    full = normalize_zh(zh)
    if full not in parts:
        parts.append(full)
    return parts


def lesson_of(entry):
    return int(entry["id"].split("-")[0])


def _is_letter(ch):
    return ch.isalpha() or ch in "œæ"


def find_word_span(text, word):
    """在 text 中找 word 的首次出现（不区分大小写，带词边界）。返回 (i, j) 或 None。"""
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


def build_cloze(entry):
    """返回 (句子, 答案)。优先显式 CLOZE，否则从例句自动挖空。"""
    eid = entry["id"]
    if eid in CLOZE:
        return CLOZE[eid]
    ex = entry["ex"][0][0]
    cands = sorted(set(entry.get("forms") or [entry["fr"]]), key=len, reverse=True)
    for cnd in cands:
        span = find_word_span(ex, cnd)
        if span:
            i, j = span
            sentence = ex[:i] + "___" + ex[j:]
            return (sentence, cnd)
    # 兜底：整词找不到就用原形整体挖空（几乎不会发生）
    return (ex, entry["fr"])


# ---------------- 判定 ----------------
def check_fr_answer(user, accepted):
    u = normalize_fr(user)
    if not u:
        return False
    for a in accepted:
        if normalize_fr(a) == u:
            return True
    return False


def check_zh_answer(user, zh):
    u = normalize_zh(user)
    if not u:
        return False
    alts = zh_alternatives(zh)
    for a in alts:
        if u == a:
            return True
        if len(a) >= 2 and a in u:
            return True
        if len(u) >= 2 and u in a:
            return True
    return False


# ---------------- 主窗口 ----------------
class App:
    def __init__(self, root):
        self.root = root
        root.title("法语单词默写器 · 新大学法语 1（Leçon 1–6）")
        root.geometry("820x640")
        root.minsize(680, 560)

        self.style = ttk.Style(root)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.base_font = ("Microsoft YaHei", 11)
        self.q_font = ("Microsoft YaHei", 17, "bold")
        self.word_font = ("Segoe UI", 15, "bold")
        root.option_add("*Font", self.base_font)

        self.entries = []
        self.queue = []
        self.idx = 0
        self.correct = 0
        self.wrong = 0
        self.wrong_entries = []
        self.current = None
        self.current_answer = None
        self.answered = False
        self._after_id = None
        self._finish_widgets = []

        self._build_settings()
        self._show_settings()

    # ===== 设置界面 =====
    def _build_settings(self):
        self.settings_frame = ttk.Frame(self.root, padding=24)
        ttk.Label(self.settings_frame, text="法语单词默写器",
                  font=("Microsoft YaHei", 20, "bold")).pack(anchor="w")
        ttk.Label(self.settings_frame,
                  text="新大学法语 1（第三版）· Leçon 1–6 期末词汇  |  共 301 词",
                  foreground="#666666").pack(anchor="w", pady=(2, 16))

        ttk.Label(self.settings_frame, text="① 选择课文", font=("Microsoft YaHei", 12, "bold")).pack(anchor="w")
        lesson_box = ttk.Frame(self.settings_frame)
        lesson_box.pack(anchor="w", pady=(4, 4))
        self.lesson_vars = {}
        for n in range(1, 7):
            v = tk.BooleanVar(value=True)
            self.lesson_vars[n] = v
            cb = ttk.Checkbutton(lesson_box, text=LESSON_NAMES[n], variable=v)
            cb.grid(row=(n - 1) // 3, column=(n - 1) % 3, sticky="w", padx=(0, 16), pady=2)
        btn_row = ttk.Frame(self.settings_frame)
        btn_row.pack(anchor="w", pady=(2, 12))
        ttk.Button(btn_row, text="全选", command=lambda: self._set_all_lessons(True)).pack(side="left")
        ttk.Button(btn_row, text="全不选", command=lambda: self._set_all_lessons(False)).pack(side="left", padx=8)

        ttk.Label(self.settings_frame, text="② 练习模式", font=("Microsoft YaHei", 12, "bold")).pack(anchor="w")
        mode_box = ttk.Frame(self.settings_frame)
        mode_box.pack(anchor="w", pady=(4, 12))
        self.mode_var = tk.StringVar(value="zh2fr")
        for val, label in [("zh2fr", "中译法（看中文，写法语）"),
                           ("fr2zh", "法译中（看法语，写中文）"),
                           ("cloze", "句子填空（用提示词的正确形式填空）")]:
            ttk.Radiobutton(mode_box, text=label, value=val, variable=self.mode_var).pack(anchor="w", pady=1)

        ttk.Label(self.settings_frame, text="③ 题目顺序", font=("Microsoft YaHei", 12, "bold")).pack(anchor="w")
        order_box = ttk.Frame(self.settings_frame)
        order_box.pack(anchor="w", pady=(4, 12))
        self.order_var = tk.StringVar(value="random")
        ttk.Radiobutton(order_box, text="随机打乱（推荐）", value="random", variable=self.order_var).pack(side="left")
        ttk.Radiobutton(order_box, text="按课文顺序", value="seq", variable=self.order_var).pack(side="left", padx=16)

        ttk.Label(self.settings_frame, text="④ 选项", font=("Microsoft YaHei", 12, "bold")).pack(anchor="w")
        self.show_after_correct = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.settings_frame, text="答对后也显示释义（默认：答对直接过）",
                        variable=self.show_after_correct).pack(anchor="w", pady=(4, 16))

        ttk.Button(self.settings_frame, text="开始练习  →", command=self.start_quiz).pack(anchor="w", ipadx=12, ipady=4)

    def _set_all_lessons(self, val):
        for v in self.lesson_vars.values():
            v.set(val)

    # ===== 测验界面 =====
    def _build_quiz(self):
        self.quiz_frame = ttk.Frame(self.root, padding=20)

        top = ttk.Frame(self.quiz_frame)
        top.pack(fill="x")
        self.progress_lbl = ttk.Label(top, text="", font=("Microsoft YaHei", 11))
        self.progress_lbl.pack(side="left")
        self.score_lbl = ttk.Label(top, text="", foreground="#2e7d32")
        self.score_lbl.pack(side="right")

        self.mode_lbl = ttk.Label(self.quiz_frame, text="", foreground="#1976d2",
                                  font=("Microsoft YaHei", 11, "bold"))
        self.mode_lbl.pack(anchor="w", pady=(12, 6))

        self.question_lbl = tk.Label(self.quiz_frame, text="", font=self.q_font,
                                     wraplength=760, justify="left", anchor="w")
        self.question_lbl.pack(anchor="w", pady=(0, 2))

        self.hint_lbl = ttk.Label(self.quiz_frame, text="", foreground="#888888")
        self.hint_lbl.pack(anchor="w", pady=(0, 8))

        input_row = ttk.Frame(self.quiz_frame)
        input_row.pack(fill="x", pady=(0, 6))
        self.answer_entry = ttk.Entry(input_row, font=("Microsoft YaHei", 14))
        self.answer_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.answer_entry.bind("<Return>", lambda e: self.submit())
        self.submit_btn = ttk.Button(input_row, text="提交", command=self.submit)
        self.submit_btn.pack(side="left", padx=(8, 0), ipadx=10, ipady=4)

        self.peek_btn = ttk.Button(self.quiz_frame, text="💡 查看释义", command=self.peek)
        self.peek_btn.pack(anchor="w", pady=(0, 8))

        self.feedback_lbl = tk.Label(self.quiz_frame, text="", font=("Microsoft YaHei", 14, "bold"),
                                     anchor="w", justify="left")
        self.feedback_lbl.pack(fill="x", pady=(0, 6))

        self.info_text = tk.Text(self.quiz_frame, height=8, wrap="word",
                                 font=("Microsoft YaHei", 11), relief="flat",
                                 bg="#f5f5f5", padx=12, pady=10, state="disabled")
        self.info_text.pack(fill="both", expand=True)

        bottom = ttk.Frame(self.quiz_frame)
        bottom.pack(fill="x", pady=(8, 0))
        self.next_btn = ttk.Button(bottom, text="下一题  →", command=self.advance)
        self.next_btn.pack(side="right", ipadx=12, ipady=4)
        ttk.Button(bottom, text="返回设置", command=self._back_to_settings).pack(side="left")

        # 文本标签配色
        self.info_text.tag_configure("head", font=("Microsoft YaHei", 13, "bold"), foreground="#1a237e")
        self.info_text.tag_configure("ok", foreground="#2e7d32", font=("Microsoft YaHei", 11, "bold"))
        self.info_text.tag_configure("bad", foreground="#c62828", font=("Microsoft YaHei", 11, "bold"))

    def _show_settings(self):
        if hasattr(self, "quiz_frame"):
            self.quiz_frame.pack_forget()
        self.settings_frame.pack(fill="both", expand=True)

    def _back_to_settings(self):
        self._cancel_after()
        self._show_settings()

    def start_quiz(self):
        lessons = [n for n, v in self.lesson_vars.items() if v.get()]
        if not lessons:
            self._toast("请至少选择一课！")
            return
        self.entries = [e for e in ALL_ENTRIES if lesson_of(e) in lessons]
        if self.order_var.get() == "random":
            random.shuffle(self.entries)
        self.queue = self.entries[:]
        self.idx = 0
        self.correct = 0
        self.wrong = 0
        self.wrong_entries = []

        if not hasattr(self, "quiz_frame"):
            self._build_quiz()
        self.settings_frame.pack_forget()
        self.quiz_frame.pack(fill="both", expand=True)
        self._show_question()

    # ===== 题目展示 =====
    def _show_question(self):
        self._cancel_after()
        self.answered = False
        self.peeked = False
        self.peek_btn.config(text="💡 查看释义", state="normal")
        self.submit_btn.config(state="normal")
        self.answer_entry.config(state="normal")
        self.answer_entry.delete(0, "end")
        self.answer_entry.focus_set()
        self.feedback_lbl.config(text="")
        self.next_btn.pack_forget()
        self._set_info("")

        if self.idx >= len(self.queue):
            self._show_finish()
            return

        self.current = self.queue[self.idx]
        e = self.current
        mode = self.mode_var.get()
        self.progress_lbl.config(text=f"第 {self.idx + 1} / {len(self.queue)} 题")
        self.score_lbl.config(text=f"✓ 正确 {self.correct}　✗ 错误 {self.wrong}")

        if mode == "zh2fr":
            self.mode_lbl.config(text="中译法 · 请写出对应的法语单词/词组")
            self.question_lbl.config(text=e["zh"])
            self.hint_lbl.config(text=f"词性：{e['pos']}" if e["pos"] else "")
            self.current_answer = list(e.get("forms") or [e["fr"]])
        elif mode == "fr2zh":
            self.mode_lbl.config(text="法译中 · 请写出对应的中文释义")
            self.question_lbl.config(text=e["fr"])
            self.hint_lbl.config(text=f"词性：{e['pos']}" if e["pos"] else "")
            self.current_answer = e["zh"]
        else:  # cloze
            self.mode_lbl.config(text="句子填空 · 用提示词的正确形式填空（注意变位 / 性数配合）")
            sentence, ans = build_cloze(e)
            self.question_lbl.config(text=sentence)
            self.hint_lbl.config(text=f"提示词：{e['fr']}" + (f"　词性：{e['pos']}" if e["pos"] else ""))
            self.current_answer = ans

    def peek(self):
        if self.current is None or self.answered:
            return
        self.peeked = True
        self.peek_btn.config(text="已查看释义", state="disabled")
        self._set_info(self._format_entry(self.current, header="📖 释义"))

    def submit(self):
        if self.current is None or self.answered:
            return
        user = self.answer_entry.get().strip()
        if not user:
            self.feedback_lbl.config(text="请输入答案后再提交。", fg="#888888")
            return
        mode = self.mode_var.get()
        if mode == "fr2zh":
            ok = check_zh_answer(user, self.current_answer)
        else:
            ok = check_fr_answer(user, [self.current_answer] if isinstance(self.current_answer, str)
                                 else self.current_answer)

        self.answered = True
        self.submit_btn.config(state="disabled")
        self.answer_entry.config(state="disabled")
        self.peek_btn.config(state="disabled")

        e = self.current
        if ok:
            self.correct += 1
            self.feedback_lbl.config(text="✓ 回答正确！", fg="#2e7d32")
            if self.show_after_correct.get():
                self._set_info(self._format_entry(e, header="✅ 答对了 · 释义"))
                self._show_next_button()
            else:
                # 直接过
                self._after_id = self.root.after(900, self.advance)
        else:
            self.wrong += 1
            self.wrong_entries.append(e)
            self.feedback_lbl.config(text="✗ 回答错误", fg="#c62828")
            correct_disp = self._correct_answer_display()
            self._set_info(self._format_entry(e, header="❌ 答错 · 释义与例句") + "\n" + correct_disp)
            self._show_next_button()

        self.score_lbl.config(text=f"✓ 正确 {self.correct}　✗ 错误 {self.wrong}")

    def _correct_answer_display(self):
        mode = self.mode_var.get()
        if mode == "zh2fr":
            e = self.current
            return f"正确答案：{e['fr']}"
        if mode == "fr2zh":
            return f"正确答案：{self.current['zh']}"
        return f"正确答案：{self.current_answer}"

    def _show_next_button(self):
        self.next_btn.pack(side="right", ipadx=12, ipady=4)

    def advance(self):
        self._cancel_after()
        self.idx += 1
        self._show_question()

    def _cancel_after(self):
        if self._after_id is not None:
            try:
                self.root.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None

    # ===== 信息面板 =====
    def _set_info(self, text):
        self.info_text.config(state="normal")
        self.info_text.delete("1.0", "end")
        if text:
            self.info_text.insert("1.0", text)
        self.info_text.config(state="disabled")

    def _format_entry(self, e, header=""):
        lines = []
        if header:
            lines.append(header + "\n")
        ipa = ("  " + e["ipa"]) if e["ipa"] else ""
        lines.append(f"【{e['fr']}】{ipa}")
        if e["pos"]:
            lines.append(f"词性：{e['pos']}")
        lines.append(f"释义：{e['zh']}")
        for ex in e["ex"]:
            lines.append(f"例句：{ex[0]}")
            lines.append(f"　　　{ex[1]}")
        if e.get("note"):
            lines.append(f"〔语法〕{e['note']}")
        return "\n".join(lines)

    # ===== 结束界面 =====
    def _show_finish(self):
        self._cancel_after()
        # 清理上一轮结束界面残留控件
        for w in self._finish_widgets:
            try:
                w.destroy()
            except tk.TclError:
                pass
        self._finish_widgets = []
        # 隐藏测验控件
        for w in self.quiz_frame.winfo_children():
            w.pack_forget()

        ttl = ttk.Label(self.quiz_frame, text="🎉 练习完成！", font=("Microsoft YaHei", 20, "bold"))
        ttl.pack(anchor="w", pady=(10, 6))
        self._finish_widgets.append(ttl)

        total = self.correct + self.wrong
        pct = round(self.correct / total * 100) if total else 0
        stat = ttk.Label(self.quiz_frame,
                         text=f"共 {total} 题　✓ 答对 {self.correct}　✗ 答错 {self.wrong}　正确率 {pct}%",
                         font=("Microsoft YaHei", 13))
        stat.pack(anchor="w", pady=(0, 12))
        self._finish_widgets.append(stat)

        if self.wrong_entries:
            lab = ttk.Label(self.quiz_frame, text="需要复习的单词：", font=("Microsoft YaHei", 12, "bold"))
            lab.pack(anchor="w")
            self._finish_widgets.append(lab)
            review = tk.Text(self.quiz_frame, wrap="word", font=("Microsoft YaHei", 11),
                             relief="flat", bg="#f5f5f5", padx=10, pady=8)
            review.pack(fill="both", expand=True, pady=(4, 8))
            for e in self.wrong_entries:
                ipa = ("  " + e["ipa"]) if e["ipa"] else ""
                review.insert("end", f"{e['fr']}{ipa}  {e['pos']}  {e['zh']}\n")
            review.config(state="disabled")
            self._finish_widgets.append(review)
        else:
            lab = ttk.Label(self.quiz_frame, text="全部答对，太棒了！👏", font=("Microsoft YaHei", 13),
                            foreground="#2e7d32")
            lab.pack(anchor="w", pady=10)
            self._finish_widgets.append(lab)

        btns = ttk.Frame(self.quiz_frame)
        btns.pack(anchor="w", pady=8)
        ttk.Button(btns, text="再练一遍（同设置）", command=self.start_quiz).pack(side="left", ipadx=10, ipady=4)
        ttk.Button(btns, text="返回设置", command=self._back_to_settings).pack(side="left", padx=8, ipadx=10, ipady=4)
        self._finish_widgets.append(btns)

    # ===== 简单提示 =====
    def _toast(self, msg):
        # 用临时标签提示（设置页）
        try:
            self._toast_lbl.destroy()
        except Exception:
            pass
        self._toast_lbl = ttk.Label(self.settings_frame, text=msg, foreground="#c62828")
        self._toast_lbl.pack(anchor="w", pady=(4, 0))


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
