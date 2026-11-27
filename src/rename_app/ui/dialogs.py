"""规则、设置与帮助对话框。"""

from __future__ import annotations

import os
import tkinter as tk
import webbrowser
from tkinter import messagebox
from typing import TYPE_CHECKING

import customtkinter as ctk

from .. import __version__
from ..constants import REPOSITORY_URL
from ..core.errors import RenameError
from ..core.rules import RULE_DEFAULTS, RULE_KEYS, make_rule, validate_rules
from ..i18n import FONT_FAMILIES, LANGUAGES, get_language, tr
from ..paths import data_dir
from .styles import ACCENT, secondary_button

if TYPE_CHECKING:
    from .main_window import RenameWindow


class RuleDialog(ctk.CTkToplevel):
    def __init__(self, master: "RenameWindow", rule: dict | None = None) -> None:
        super().__init__(master)
        self.result: dict | None = None
        self._original = dict(rule) if rule else None
        self._widgets: dict[str, object] = {}
        self._maps: dict[str, dict[str, str]] = {}
        self.title(tr("edit_rule" if rule else "add_rule"))
        self.geometry("540x650")
        self.minsize(480, 560)
        self.transient(master)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        ctk.CTkLabel(self, text=tr("rule_type"), font=master.ui_font(bold=True)).grid(row=0, column=0, sticky="w", padx=22, pady=(20, 6))
        labels = [tr(f"rule.{kind}") for kind in RULE_KEYS]
        self.type_box = ctk.CTkComboBox(self, values=labels, state="readonly", command=self._rebuild, font=master.ui_font())
        self.type_box.grid(row=1, column=0, sticky="ew", padx=22)
        initial_kind = self._original.get("type", "prefix") if self._original else "prefix"
        self.type_box.set(tr(f"rule.{initial_kind}"))
        self.form = ctk.CTkScrollableFrame(self)
        self.form.grid(row=2, column=0, sticky="nsew", padx=16, pady=14)
        self.form.grid_columnconfigure(0, weight=1)
        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.grid(row=3, column=0, sticky="ew", padx=22, pady=(0, 18))
        secondary_button(buttons, text=tr("cancel"), width=110, command=self.destroy).pack(side="right")
        ctk.CTkButton(buttons, text=tr("confirm"), width=110, command=self._confirm).pack(side="right", padx=(0, 10))
        self._rebuild()
        self.after(80, self._activate)

    def _activate(self) -> None:
        try:
            self.grab_set()
            self.focus_set()
        except tk.TclError:
            pass

    @property
    def kind(self) -> str:
        label = self.type_box.get()
        return next((key for key in RULE_KEYS if tr(f"rule.{key}") == label), "prefix")

    def _entry(self, key: str, label: str, value: object) -> None:
        row = self.form.grid_size()[1]
        ctk.CTkLabel(self.form, text=label, font=self.master.ui_font()).grid(row=row, column=0, sticky="w", padx=6, pady=(8, 4))
        widget = ctk.CTkEntry(self.form, font=self.master.ui_font())
        widget.insert(0, str(value))
        widget.grid(row=row + 1, column=0, sticky="ew", padx=6)
        self._widgets[key] = widget

    def _combo(self, key: str, label: str, values: list[tuple[str, str]], selected: str) -> None:
        row = self.form.grid_size()[1]
        ctk.CTkLabel(self.form, text=label, font=self.master.ui_font()).grid(row=row, column=0, sticky="w", padx=6, pady=(8, 4))
        labels = [text for _, text in values]
        mapping = {text: value for value, text in values}
        widget = ctk.CTkComboBox(self.form, values=labels, state="readonly", font=self.master.ui_font())
        widget.set(next((text for value, text in values if value == selected), labels[0]))
        widget.grid(row=row + 1, column=0, sticky="ew", padx=6)
        self._widgets[key] = widget
        self._maps[key] = mapping

    def _rebuild(self, _value: str | None = None) -> None:
        for child in self.form.winfo_children():
            child.destroy()
        self._widgets.clear()
        self._maps.clear()
        kind = self.kind
        old = self._original if self._original and self._original.get("type") == kind else {}
        rule = make_rule(kind, **{key: value for key, value in old.items() if key != "type"})
        if kind in {"prefix", "suffix", "remove_chars"}:
            self._entry("text", tr("content" if kind != "remove_chars" else "chars_to_remove"), rule["text"])
        elif kind == "insert_at":
            self._entry("pos", tr("insert_pos"), rule["pos"])
            self._entry("text", tr("insert_content"), rule["text"])
        elif kind == "replace":
            self._entry("find", tr("find"), rule["find"])
            self._entry("replace", tr("replace_with"), rule["replace"])
            variable = tk.BooleanVar(value=bool(rule["regex"]))
            ctk.CTkCheckBox(self.form, text=tr("use_regex"), variable=variable, font=self.master.ui_font()).grid(sticky="w", padx=6, pady=12)
            self._widgets["regex"] = variable
        elif kind in {"truncate_start", "truncate_end", "keep_start", "keep_end"}:
            self._entry("count", tr("char_count"), rule["count"])
        elif kind == "case":
            self._combo("mode", tr("case_mode"), [("upper", tr("upper")), ("lower", tr("lower")), ("title", tr("title_case")), ("capitalize", tr("capitalize"))], rule["mode"])
        elif kind == "index":
            self._entry("start", tr("index_start"), rule["start"])
            self._entry("step", tr("index_step"), rule["step"])
            self._entry("digits", tr("index_digits"), rule["digits"])
            self._combo("position", tr("position"), [(key, tr(f"{key}_position")) for key in ("prefix", "suffix", "replace")], rule["position"])
        elif kind == "datetime":
            self._combo("source", tr("time_source"), [(key, tr(key)) for key in ("now", "mtime", "ctime", "atime")], rule["source"])
            self._entry("fmt", tr("date_fmt"), rule["fmt"])
            self._combo("position", tr("position"), [("prefix", tr("prefix_position")), ("suffix", tr("suffix_position"))], rule["position"])
        elif kind == "replace_ext":
            self._entry("ext", tr("new_ext"), rule["ext"])
        elif kind == "clear":
            ctk.CTkLabel(self.form, text=tr("rule.clear"), justify="left", font=self.master.ui_font()).grid(sticky="w", padx=6, pady=12)

    def _confirm(self) -> None:
        candidate = {"type": self.kind}
        for key, widget in self._widgets.items():
            value = widget.get()
            if key in self._maps:
                value = self._maps[key].get(value, value)
            if key in {"pos", "count", "start", "step", "digits"}:
                try:
                    value = int(value)
                except (TypeError, ValueError):
                    messagebox.showerror(tr("error"), tr("invalid_preview", n=1), parent=self)
                    return
            candidate[key] = value
        try:
            self.result = validate_rules([candidate])[0]
        except RenameError as exc:
            messagebox.showerror(tr("error"), str(exc), parent=self)
            return
        self.destroy()


class SettingsDialog(ctk.CTkToplevel):
    def __init__(self, master: "RenameWindow") -> None:
        super().__init__(master)
        self.app = master
        self.title(tr("settings"))
        self.geometry("600x610")
        self.minsize(540, 540)
        self.transient(master)
        self.grid_columnconfigure(0, weight=1)
        body = ctk.CTkScrollableFrame(self)
        body.pack(fill="both", expand=True, padx=18, pady=(18, 8))
        body.grid_columnconfigure(0, weight=1)
        self.body = body
        self._section("appearance", 0)
        themes = [("system", tr("system")), ("dark", tr("dark")), ("light", tr("light"))]
        self.theme_map = {label: value for value, label in themes}
        self.theme_box = self._combo(1, "theme", [label for _, label in themes], tr(master.config.values["theme"]), self._theme_changed)
        language_labels = list(LANGUAGES.values())
        self.language_box = self._combo(2, "language", language_labels, LANGUAGES[get_language()], self._language_changed)
        self.font_box = self._combo(3, "font", FONT_FAMILIES, master.config.values["font_family"], self._font_changed)
        size_frame = ctk.CTkFrame(body, fg_color="transparent")
        size_frame.grid(row=4, column=0, sticky="ew", pady=6)
        ctk.CTkLabel(size_frame, text=tr("font_size"), font=master.ui_font(), width=130, anchor="w").pack(side="left")
        self.size_label = ctk.CTkLabel(size_frame, text=str(master.config.values["font_size"]), width=32)
        self.size_label.pack(side="right")
        self.size_slider = ctk.CTkSlider(size_frame, from_=9, to=20, number_of_steps=11, command=self._size_drag)
        self.size_slider.set(master.config.values["font_size"])
        self.size_slider.pack(side="right", padx=8)
        self.size_slider.bind("<ButtonRelease-1>", self._size_changed)
        self._section("storage", 5)
        count, size = master.history.info()
        self.history_label = ctk.CTkLabel(body, text=tr("history_info", count=count, size=size / 1024 / 1024), font=master.ui_font())
        self.history_label.grid(row=6, column=0, sticky="w", pady=(6, 4))
        history_buttons = ctk.CTkFrame(body, fg_color="transparent")
        history_buttons.grid(row=7, column=0, sticky="ew")
        secondary_button(history_buttons, text=tr("clear_history"), command=self._clear_history).pack(side="left")
        secondary_button(history_buttons, text=tr("open_data"), command=self._open_data).pack(side="left", padx=8)
        self._section("about", 8)
        ctk.CTkLabel(body, text=f"{tr('app_title')}  v{__version__}", font=master.ui_font(bold=True)).grid(row=9, column=0, sticky="w", pady=6)
        secondary_button(body, text=tr("repository"), command=lambda: webbrowser.open(REPOSITORY_URL)).grid(row=10, column=0, sticky="w", pady=6)
        ctk.CTkButton(self, text=tr("close"), width=110, command=self.destroy).pack(pady=(0, 16))
        self.after(80, self.grab_set)

    def _section(self, key: str, row: int) -> None:
        ctk.CTkLabel(self.body, text=tr(key), text_color=ACCENT, font=self.app.ui_font(2, True)).grid(row=row, column=0, sticky="w", pady=(14, 4))

    def _combo(self, row: int, key: str, values: list[str], selected: str, command) -> ctk.CTkComboBox:
        frame = ctk.CTkFrame(self.body, fg_color="transparent")
        frame.grid(row=row, column=0, sticky="ew", pady=6)
        ctk.CTkLabel(frame, text=tr(key), font=self.app.ui_font(), width=130, anchor="w").pack(side="left")
        widget = ctk.CTkComboBox(frame, values=values, state="readonly", font=self.app.ui_font(), command=command)
        widget.set(selected)
        widget.pack(side="right", fill="x", expand=True)
        return widget

    def _theme_changed(self, value: str) -> None:
        self.app.config.values["theme"] = self.theme_map.get(value, "system")
        self.app.config.save()
        self.app.apply_appearance()

    def _language_changed(self, value: str) -> None:
        code = next((key for key, label in LANGUAGES.items() if label == value), "zh-CN")
        if code == get_language():
            return
        self.app.change_language(code)
        self.destroy()
        self.app.after(80, lambda: SettingsDialog(self.app))

    def _font_changed(self, value: str) -> None:
        self.app.config.values["font_family"] = value
        self.app.config.save()
        self.app.rebuild_ui()
        self.destroy()
        self.app.after(80, lambda: SettingsDialog(self.app))

    def _size_drag(self, value: float) -> None:
        self.size_label.configure(text=str(round(value)))

    def _size_changed(self, _event=None) -> None:
        size = round(self.size_slider.get())
        if size == self.app.config.values["font_size"]:
            return
        self.app.config.values["font_size"] = size
        self.app.config.save()
        self.app.rebuild_ui()
        self.destroy()
        self.app.after(80, lambda: SettingsDialog(self.app))

    def _clear_history(self) -> None:
        if not messagebox.askyesno(tr("clear_history"), tr("clear_history_confirm"), parent=self):
            return
        count = self.app.history.clear()
        _, size = self.app.history.info()
        self.history_label.configure(text=tr("history_info", count=self.app.history.info()[0], size=size / 1024 / 1024))
        messagebox.showinfo(tr("done"), tr("history_cleared", n=count), parent=self)

    def _open_data(self) -> None:
        data_dir().mkdir(parents=True, exist_ok=True)
        os.startfile(data_dir())


class HelpDialog(ctk.CTkToplevel):
    def __init__(self, master: "RenameWindow") -> None:
        super().__init__(master)
        self.title(tr("help"))
        self.geometry("680x600")
        self.transient(master)
        box = ctk.CTkTextbox(self, wrap="word", font=master.ui_font())
        box.pack(fill="both", expand=True, padx=18, pady=18)
        box.insert("1.0", tr("help_text"))
        box.configure(state="disabled")
        ctk.CTkButton(self, text=tr("close"), width=110, command=self.destroy).pack(pady=(0, 16))
