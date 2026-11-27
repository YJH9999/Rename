"""Rename 主窗口。所有耗时任务均在工作线程执行。"""

from __future__ import annotations

import copy
import csv
import datetime as dt
import os
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

from .. import __version__
from ..config import ConfigStore
from ..core.errors import HistoryError, RenameError, RuleValidationError
from ..core.history import HistoryStore
from ..core.models import FileItem, PlanResult
from ..core.operations import execute_plan
from ..core.planner import build_plan
from ..core.rules import validate_rules
from ..core.scanner import filter_files, list_files, sort_files
from ..i18n import rule_summary, set_language, tr
from ..logging_config import configure_logging
from ..presets import PresetStore
from .dialogs import HelpDialog, RuleDialog, SettingsDialog
from .styles import ACCENT, ACCENT_HOVER, DANGER, SUCCESS, configure_tree, secondary_button


class RenameWindow(ctk.CTk):
    def __init__(self, config: ConfigStore | None = None) -> None:
        super().__init__()
        self.logger = configure_logging()
        self.config = config or ConfigStore()
        self.history = HistoryStore()
        self.presets = PresetStore()
        set_language(self.config.values["language"])
        self.apply_appearance()
        self.title(f"{tr('app_title')}  {__version__}")
        self.minsize(1020, 650)
        try:
            self.geometry(self.config.values["window_geometry"])
        except tk.TclError:
            self.geometry("1280x780")
        self.folder: Path | None = None
        self._all_files: list[FileItem] = []
        self._files: list[FileItem] = []
        self._display_files: list[FileItem] = []
        self._plan: PlanResult | None = None
        self._busy = False
        self._closing = False
        self._events = queue.Queue()
        self._cancel_event = threading.Event()
        self._scan_generation = 0
        self._preview_generation = 0
        self._preview_job: str | None = None
        self.rules = self._load_saved_rules()
        self._build_ui()
        self._bind_shortcuts()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        if self.config.values["recent_folders"]:
            recent = Path(self.config.values["recent_folders"][0])
            if recent.is_dir():
                self.folder_entry.insert(0, str(recent))
        self.after(50, self._drain_events)
        self.after(120, self._refresh_rule_list)

    def _post(self, callback) -> None:
        """工作线程只投递事件，绝不直接调用 Tk。"""
        if not self._closing:
            self._events.put(callback)

    def _drain_events(self) -> None:
        if self._closing:
            return
        while True:
            try:
                callback = self._events.get_nowait()
            except queue.Empty:
                break
            callback()
        self.after(50, self._drain_events)

    def _load_saved_rules(self) -> list[dict]:
        try:
            return validate_rules(self.config.values["rules"])
        except RuleValidationError as exc:
            self.logger.warning("忽略无效的历史规则：%s", exc)
            return []

    def ui_font(self, offset: int = 0, bold: bool = False) -> tuple:
        return (self.config.values["font_family"], self.config.values["font_size"] + offset, "bold" if bold else "normal")

    def apply_appearance(self) -> None:
        ctk.set_appearance_mode(self.config.values["theme"])
        ctk.set_default_color_theme("blue")
        if hasattr(self, "tree"):
            self._style_native_widgets()

    def change_language(self, code: str) -> None:
        self.config.values["language"] = code
        self.config.save()
        set_language(code)
        self.rebuild_ui()

    def _build_ui(self) -> None:
        self.title(f"{tr('app_title')}  {__version__}")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 10))
        header.grid_columnconfigure(0, weight=1)
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(title_box, text=tr("app_title"), text_color=ACCENT, font=self.ui_font(7, True)).pack(anchor="w")
        ctk.CTkLabel(title_box, text=tr("subtitle"), text_color=("gray45", "gray65"), font=self.ui_font()).pack(anchor="w")
        secondary_button(header, text=tr("help"), width=82, command=lambda: HelpDialog(self)).grid(row=0, column=1, padx=5)
        secondary_button(header, text=tr("settings"), width=82, command=lambda: SettingsDialog(self)).grid(row=0, column=2, padx=(5, 0))

        location = ctk.CTkFrame(self)
        location.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))
        location.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(location, text=tr("choose_folder"), font=self.ui_font(bold=True)).grid(row=0, column=0, padx=(16, 8), pady=(14, 6))
        self.folder_entry = ctk.CTkEntry(location, placeholder_text=tr("folder_placeholder"), font=self.ui_font())
        self.folder_entry.grid(row=0, column=1, sticky="ew", pady=(14, 6))
        self.folder_entry.bind("<Return>", lambda _event: self.refresh())
        ctk.CTkButton(location, text=tr("browse"), width=84, command=self.choose_folder).grid(row=0, column=2, padx=8, pady=(14, 6))
        secondary_button(location, text=tr("open"), width=84, command=self.open_folder).grid(row=0, column=3, padx=(0, 8), pady=(14, 6))
        secondary_button(location, text=tr("refresh"), width=76, command=self.refresh).grid(row=0, column=4, padx=(0, 16), pady=(14, 6))
        self.search_var = tk.StringVar()
        self.extension_var = tk.StringVar()
        self.subfolders_var = tk.BooleanVar(value=self.config.values["include_subfolders"])
        self.hidden_var = tk.BooleanVar(value=self.config.values["include_hidden"])
        self.search_var.trace_add("write", lambda *_: self._schedule_preview(300))
        self.extension_var.trace_add("write", lambda *_: self._schedule_preview(300))
        ctk.CTkEntry(location, textvariable=self.search_var, placeholder_text=tr("search"), width=220).grid(row=1, column=0, columnspan=2, sticky="ew", padx=(16, 8), pady=(4, 14))
        ctk.CTkEntry(location, textvariable=self.extension_var, placeholder_text=tr("extension_filter"), width=210).grid(row=1, column=2, columnspan=2, sticky="ew", pady=(4, 14))
        checks = ctk.CTkFrame(location, fg_color="transparent")
        checks.grid(row=1, column=4, sticky="e", padx=(8, 16), pady=(4, 14))
        ctk.CTkCheckBox(checks, text=tr("include_subfolders"), variable=self.subfolders_var, font=self.ui_font(-1), command=self._scan_options_changed).pack(anchor="e")
        ctk.CTkCheckBox(checks, text=tr("include_hidden"), variable=self.hidden_var, font=self.ui_font(-1), command=self._scan_options_changed).pack(anchor="e")

        self.paned = tk.PanedWindow(self, orient="horizontal", sashwidth=6, sashrelief="flat", borderwidth=0)
        self.paned.grid(row=2, column=0, sticky="nsew", padx=20)
        file_card = ctk.CTkFrame(self.paned)
        file_card.grid_columnconfigure(0, weight=1)
        file_card.grid_rowconfigure(1, weight=1)
        file_toolbar = ctk.CTkFrame(file_card, fg_color="transparent")
        file_toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=12, pady=(12, 6))
        for text, command in ((tr("select_all"), lambda: self.select_all(True)), (tr("select_none"), lambda: self.select_all(False)), (tr("invert"), self.invert_selection)):
            secondary_button(file_toolbar, text=text, width=72, height=28, font=self.ui_font(-1), command=command).pack(side="left", padx=(0, 5))
        self.count_label = ctk.CTkLabel(file_toolbar, text=tr("ready"), font=self.ui_font(-1), text_color=("gray45", "gray65"))
        self.count_label.pack(side="right")
        tree_frame = ctk.CTkFrame(file_card, fg_color="transparent")
        tree_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=12, pady=(0, 12))
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(tree_frame, columns=("selected", "name", "new", "size", "mtime"), show="headings", style="Rename.Treeview")
        columns = (("selected", "selected_header", 52, "center", False), ("name", "original_name", 260, "w", True),
                   ("new", "new_name", 280, "w", True), ("size", "size", 80, "e", False), ("mtime", "modified", 140, "center", False))
        for key, label, width, anchor, stretch in columns:
            self.tree.heading(key, text=tr(label))
            self.tree.column(key, width=width, minwidth=45, anchor=anchor, stretch=stretch)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tree.bind("<Button-1>", self._tree_click)
        self.tree.bind("<space>", self._tree_space)

        rule_card = ctk.CTkFrame(self.paned, width=365)
        rule_card.grid_columnconfigure(0, weight=1)
        rule_card.grid_rowconfigure(2, weight=1)
        ctk.CTkLabel(rule_card, text=tr("rules"), text_color=ACCENT, font=self.ui_font(2, True)).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 0))
        ctk.CTkLabel(rule_card, text=tr("rules_hint"), font=self.ui_font(-1), text_color=("gray45", "gray65")).grid(row=1, column=0, sticky="w", padx=16, pady=(2, 8))
        self.rule_list = tk.Listbox(rule_card, font=self.ui_font(), borderwidth=0, highlightthickness=0, activestyle="none", exportselection=False)
        self.rule_list.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 8))
        self.rule_list.bind("<Double-Button-1>", lambda _event: self.edit_rule())
        self.rule_list.bind("<Delete>", lambda _event: self.delete_rule())
        actions = ctk.CTkFrame(rule_card, fg_color="transparent")
        actions.grid(row=3, column=0, sticky="ew", padx=14)
        for index, (key, command) in enumerate((("add", self.add_rule), ("edit", self.edit_rule), ("duplicate", self.duplicate_rule), ("delete", self.delete_rule), ("up", lambda: self.move_rule(-1)), ("down", lambda: self.move_rule(1)))):
            button = ctk.CTkButton(actions, text=tr(key), font=self.ui_font(-1), height=28, command=command) if key == "add" else secondary_button(actions, text=tr(key), font=self.ui_font(-1), height=28, command=command)
            button.grid(row=index // 3, column=index % 3, padx=2, pady=2, sticky="ew")
            actions.grid_columnconfigure(index % 3, weight=1)
        self.keep_ext_var = tk.BooleanVar(value=self.config.values["keep_extensions"])
        self.auto_resolve_var = tk.BooleanVar(value=self.config.values["auto_resolve"])
        options = ctk.CTkFrame(rule_card, fg_color="transparent")
        options.grid(row=4, column=0, sticky="ew", padx=16, pady=(8, 2))
        ctk.CTkCheckBox(options, text=tr("keep_extensions"), variable=self.keep_ext_var, font=self.ui_font(-1), command=self._options_changed).pack(side="left")
        ctk.CTkCheckBox(options, text=tr("auto_resolve"), variable=self.auto_resolve_var, font=self.ui_font(-1), command=self._options_changed).pack(side="left", padx=8)
        sort_row = ctk.CTkFrame(rule_card, fg_color="transparent")
        sort_row.grid(row=5, column=0, sticky="ew", padx=16, pady=4)
        ctk.CTkLabel(sort_row, text=tr("sort_by"), font=self.ui_font(-1)).pack(side="left")
        self._sort_labels = {"name": tr("sort_name"), "mtime": tr("sort_mtime"), "size": tr("sort_size")}
        self._sort_values = {value: key for key, value in self._sort_labels.items()}
        self.sort_box = ctk.CTkComboBox(sort_row, values=list(self._sort_labels.values()), width=120, state="readonly", command=self._sort_changed, font=self.ui_font(-1))
        self.sort_box.set(self._sort_labels[self.config.values["sort_mode"]])
        self.sort_box.pack(side="left", padx=6)
        self.descending_var = tk.BooleanVar(value=self.config.values["sort_descending"])
        ctk.CTkCheckBox(sort_row, text=tr("descending"), variable=self.descending_var, font=self.ui_font(-1), command=self._sort_changed).pack(side="left")
        preset_box = ctk.CTkFrame(rule_card, fg_color="transparent")
        preset_box.grid(row=6, column=0, sticky="ew", padx=16, pady=(6, 14))
        preset_box.grid_columnconfigure(0, weight=1)
        self.preset_box = ctk.CTkComboBox(preset_box, values=self.presets.names, state="readonly", font=self.ui_font(-1))
        self.preset_box.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 4))
        for column, (key, command) in enumerate((("load", self.load_preset), ("save", self.save_preset), ("import", self.import_preset), ("export", self.export_preset))):
            secondary_button(preset_box, text=tr(key), height=27, font=self.ui_font(-1), command=command).grid(row=1, column=column, padx=2, sticky="ew")
            preset_box.grid_columnconfigure(column, weight=1)
        secondary_button(rule_card, text=tr("clear"), height=26, font=self.ui_font(-1), command=self.clear_rules).grid(row=7, column=0, sticky="ew", padx=16, pady=(0, 12))
        self.paned.add(file_card, minsize=540, stretch="always")
        self.paned.add(rule_card, minsize=340, width=375, stretch="never")

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=3, column=0, sticky="ew", padx=20, pady=(10, 16))
        footer.grid_columnconfigure(0, weight=1)
        self.status_label = ctk.CTkLabel(footer, text=tr("ready"), anchor="w", font=self.ui_font(-1))
        self.status_label.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        secondary_button(footer, text=tr("export_preview"), width=100, command=self.export_preview).grid(row=0, column=1, padx=4)
        secondary_button(footer, text=tr("undo"), width=120, command=self.undo).grid(row=0, column=2, padx=4)
        self.run_button = ctk.CTkButton(footer, text=tr("execute"), width=150, height=38, font=self.ui_font(1, True), fg_color=ACCENT, hover_color=ACCENT_HOVER, command=self.execute)
        self.run_button.grid(row=0, column=3, padx=(4, 0))
        self.progress = ctk.CTkProgressBar(footer, height=6, mode="determinate")
        self.progress.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(8, 0))
        self.progress.set(0)
        self._style_native_widgets()
        self._refresh_rule_list()
        self._apply_filters_and_preview()

    def _style_native_widgets(self) -> None:
        configure_tree(ttk.Style(self), self.config.values["font_size"], self.config.values["font_family"])
        dark = ctk.get_appearance_mode() == "Dark"
        background = "#18202E" if dark else "#FFFFFF"
        foreground = "#E5E7EB" if dark else "#172033"
        selected = "#1E4F91" if dark else "#D8E7FF"
        self.paned.configure(bg="#2B3546" if dark else "#CBD5E1")
        self.rule_list.configure(bg=background, fg=foreground, selectbackground=selected, selectforeground=foreground)
        self.tree.tag_configure("changed", foreground="#4ADE80" if dark else "#15803D")
        self.tree.tag_configure("unchanged", foreground="#94A3B8" if dark else "#64748B")
        self.tree.tag_configure("error", foreground="#F87171" if dark else "#B91C1C")

    def rebuild_ui(self) -> None:
        if self._preview_job:
            try:
                self.after_cancel(self._preview_job)
            except tk.TclError:
                pass
            self._preview_job = None
        self._preview_generation += 1
        for child in self.winfo_children():
            child.destroy()
        self._build_ui()

    def _bind_shortcuts(self) -> None:
        self.bind("<Control-o>", lambda _event: self.choose_folder())
        self.bind("<F5>", lambda _event: self.refresh())
        self.bind("<Control-a>", lambda _event: self.select_all(True))
        self.bind("<Control-Return>", lambda _event: self.execute())
        self.bind("<Control-z>", lambda _event: self.undo())

    def choose_folder(self) -> None:
        folder = filedialog.askdirectory(title=tr("choose_folder"), initialdir=str(self.folder) if self.folder else None)
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)
            self.refresh()

    def open_folder(self) -> None:
        path = Path(self.folder_entry.get().strip())
        if path.is_dir():
            os.startfile(path)
        else:
            messagebox.showwarning(tr("warning"), tr("no_folder"), parent=self)

    def _scan_options_changed(self) -> None:
        self.config.values["include_subfolders"] = self.subfolders_var.get()
        self.config.values["include_hidden"] = self.hidden_var.get()
        self.config.save()
        self.refresh()

    def refresh(self) -> None:
        if self._busy:
            return
        raw = self.folder_entry.get().strip().strip('"')
        path = Path(raw).expanduser() if raw else None
        if path is None or not path.is_dir():
            messagebox.showwarning(tr("warning"), tr("no_folder"), parent=self)
            return
        self.folder = path.resolve()
        self._scan_generation += 1
        generation = self._scan_generation
        self.status_label.configure(text=tr("scanning"), text_color=ACCENT)
        include_subfolders = self.subfolders_var.get()
        include_hidden = self.hidden_var.get()

        def worker() -> None:
            try:
                files = list_files(self.folder, include_subfolders, include_hidden)
                self._post(lambda: self._scan_done(generation, files))
            except (OSError, ValueError) as exc:
                self._post(lambda error=exc: self._background_error(error))

        threading.Thread(target=worker, name="file-scan", daemon=True).start()

    def _scan_done(self, generation: int, files: list[FileItem]) -> None:
        if self._closing or generation != self._scan_generation:
            return
        self._all_files = files
        self.config.remember_folder(str(self.folder))
        self.status_label.configure(text=tr("files_found", n=len(files)), text_color=("gray45", "gray65"))
        self._apply_filters_and_preview()

    def _apply_filters_and_preview(self) -> None:
        if not hasattr(self, "search_var"):
            return
        self._files = filter_files(self._all_files, self.search_var.get(), self.extension_var.get())
        self._schedule_preview()

    def _schedule_preview(self, delay: int = 180) -> None:
        if self._closing or self._busy or not hasattr(self, "tree"):
            return
        if self._preview_job:
            self.after_cancel(self._preview_job)
        self._preview_job = self.after(delay, self._start_preview)

    def _start_preview(self) -> None:
        self._preview_job = None
        self._plan = None  # 防止在新结果返回前执行旧预览
        self._files = filter_files(self._all_files, self.search_var.get(), self.extension_var.get())
        self._preview_generation += 1
        generation = self._preview_generation
        files = copy.copy(self._files)
        rules = copy.deepcopy(self.rules)
        options = (self.keep_ext_var.get(), self.config.values["sort_mode"], self.descending_var.get(), self.auto_resolve_var.get())
        self._display_files = sort_files(self._files, options[1], options[2])

        def worker() -> None:
            try:
                result = build_plan(files, rules, keep_extensions=options[0], sort_mode=options[1], descending=options[2], auto_resolve=options[3])
                self._post(lambda: self._preview_done(generation, result))
            except RenameError as exc:
                self._post(lambda error=exc: self._preview_error(generation, error))

        threading.Thread(target=worker, name="rename-preview", daemon=True).start()

    def _preview_done(self, generation: int, result: PlanResult) -> None:
        if self._closing or generation != self._preview_generation:
            return
        self._plan = result
        self._render_tree()
        selected = sum(item.selected for item in self._files)
        self.count_label.configure(text=tr("selected_changed", selected=selected, changed=result.change_count, errors=result.error_count))
        self.status_label.configure(text=tr("no_files") if not self._files else tr("files_found", n=len(self._files)), text_color=DANGER if result.error_count else ("gray45", "gray65"))

    def _preview_error(self, generation: int, error: Exception) -> None:
        if self._closing or generation != self._preview_generation:
            return
        self._plan = None
        self._render_tree()
        self.status_label.configure(text=str(error), text_color=DANGER)

    def _render_tree(self) -> None:
        self.tree.delete(*self.tree.get_children())
        for index, item in enumerate(self._display_files):
            preview = self._plan.previews.get(item.path) if self._plan else None
            new_name = preview.new_name if preview else item.name
            tag = "unchanged"
            if item.selected and preview:
                tag = "error" if preview.errors else ("changed" if preview.changed else "unchanged")
            if preview and preview.errors:
                new_name = f"{item.name} — {'; '.join(preview.errors)}"
            self.tree.insert("", "end", iid=str(index), values=("☑" if item.selected else "☐", item.relative_path, new_name, self._format_size(item.size), dt.datetime.fromtimestamp(item.mtime).strftime("%Y-%m-%d %H:%M")), tags=(tag,))

    @staticmethod
    def _format_size(size: int) -> str:
        if size >= 1024 * 1024:
            return f"{size / 1024 / 1024:.1f} MB"
        if size >= 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size} B"

    def _tree_click(self, event) -> str | None:
        if self.tree.identify_region(event.x, event.y) == "cell" and self.tree.identify_column(event.x) == "#1":
            row = self.tree.identify_row(event.y)
            if row:
                self._toggle_row(int(row))
                return "break"
        return None

    def _tree_space(self, _event) -> str:
        row = self.tree.focus()
        if row:
            self._toggle_row(int(row))
        return "break"

    def _toggle_row(self, index: int) -> None:
        if 0 <= index < len(self._display_files):
            item = self._display_files[index]
            item.selected = not item.selected
            self._schedule_preview(50)

    def select_all(self, selected: bool) -> None:
        for item in self._files:
            item.selected = selected
        self._schedule_preview(30)

    def invert_selection(self) -> None:
        for item in self._files:
            item.selected = not item.selected
        self._schedule_preview(30)

    def _options_changed(self) -> None:
        self.config.values["keep_extensions"] = self.keep_ext_var.get()
        self.config.values["auto_resolve"] = self.auto_resolve_var.get()
        self.config.save()
        self._schedule_preview(30)

    def _sort_changed(self, _value: str | None = None) -> None:
        self.config.values["sort_mode"] = self._sort_values.get(self.sort_box.get(), "name")
        self.config.values["sort_descending"] = self.descending_var.get()
        self.config.save()
        self._schedule_preview(30)

    def _selected_rule(self) -> int | None:
        selection = self.rule_list.curselection()
        return selection[0] if selection else None

    def _refresh_rule_list(self) -> None:
        if not hasattr(self, "rule_list") or not self.rule_list.winfo_exists():
            return
        selected = self.rule_list.curselection()
        self.rule_list.delete(0, "end")
        if not self.rules:
            self.rule_list.insert("end", tr("empty_rules"))
            self.rule_list.configure(state="disabled")
        else:
            self.rule_list.configure(state="normal")
            for index, rule in enumerate(self.rules, 1):
                self.rule_list.insert("end", f"{index}.  {rule_summary(rule)}")
            if selected and selected[0] < len(self.rules):
                self.rule_list.selection_set(selected[0])

    def _rules_changed(self) -> None:
        self.config.values["rules"] = copy.deepcopy(self.rules)
        self.config.save()
        self._refresh_rule_list()
        self._schedule_preview(40)

    def add_rule(self) -> None:
        dialog = RuleDialog(self)
        self.wait_window(dialog)
        if dialog.result:
            self.rules.append(dialog.result)
            self._rules_changed()

    def edit_rule(self) -> None:
        index = self._selected_rule()
        if index is None or not self.rules:
            return
        dialog = RuleDialog(self, self.rules[index])
        self.wait_window(dialog)
        if dialog.result:
            self.rules[index] = dialog.result
            self._rules_changed()

    def duplicate_rule(self) -> None:
        index = self._selected_rule()
        if index is not None and self.rules:
            self.rules.insert(index + 1, copy.deepcopy(self.rules[index]))
            self._rules_changed()

    def delete_rule(self) -> None:
        index = self._selected_rule()
        if index is not None and self.rules:
            del self.rules[index]
            self._rules_changed()

    def clear_rules(self) -> None:
        if self.rules and messagebox.askyesno(tr("warning"), tr("clear_rules_confirm"), parent=self):
            self.rules.clear()
            self._rules_changed()

    def move_rule(self, offset: int) -> None:
        index = self._selected_rule()
        if index is None:
            return
        new_index = index + offset
        if 0 <= new_index < len(self.rules):
            self.rules[index], self.rules[new_index] = self.rules[new_index], self.rules[index]
            self._rules_changed()
            self.rule_list.selection_clear(0, "end")
            self.rule_list.selection_set(new_index)

    def _selected_preset(self) -> str:
        name = self.preset_box.get()
        if not name:
            raise ValueError(tr("no_preset"))
        return name

    def load_preset(self) -> None:
        try:
            self.rules = self.presets.get(self._selected_preset())
            self._rules_changed()
            self.status_label.configure(text=tr("preset_loaded"), text_color=SUCCESS)
        except (KeyError, ValueError) as exc:
            messagebox.showwarning(tr("warning"), str(exc) or tr("no_preset"), parent=self)

    def save_preset(self) -> None:
        if not self.rules:
            messagebox.showwarning(tr("warning"), tr("no_rules"), parent=self)
            return
        dialog = ctk.CTkInputDialog(text=tr("preset_name"), title=tr("save"))
        name = dialog.get_input()
        if not name:
            return
        try:
            self.presets.save(name, self.rules)
            self.preset_box.configure(values=self.presets.names)
            self.preset_box.set(name)
        except (OSError, ValueError, RenameError) as exc:
            messagebox.showerror(tr("error"), str(exc), parent=self)

    def import_preset(self) -> None:
        filename = filedialog.askopenfilename(filetypes=[("Rename preset", "*.json")])
        if not filename:
            return
        try:
            name = self.presets.import_file(Path(filename))
            self.preset_box.configure(values=self.presets.names)
            self.preset_box.set(name)
        except (OSError, ValueError, RenameError) as exc:
            messagebox.showerror(tr("error"), str(exc), parent=self)

    def export_preset(self) -> None:
        try:
            name = self._selected_preset()
        except ValueError as exc:
            messagebox.showwarning(tr("warning"), str(exc), parent=self)
            return
        filename = filedialog.asksaveasfilename(defaultextension=".json", initialfile=f"{name}.json", filetypes=[("Rename preset", "*.json")])
        if filename:
            try:
                self.presets.export(Path(filename), name)
            except (OSError, KeyError) as exc:
                messagebox.showerror(tr("error"), str(exc), parent=self)

    def execute(self) -> None:
        if self._busy:
            self._cancel_event.set()
            return
        if not self.rules:
            messagebox.showwarning(tr("warning"), tr("no_rules"), parent=self)
            return
        if not any(item.selected for item in self._files):
            messagebox.showwarning(tr("warning"), tr("no_selection"), parent=self)
            return
        if self._plan is None:
            self._start_preview()
            return
        if self._plan.error_count:
            messagebox.showwarning(tr("warning"), tr("invalid_preview", n=self._plan.error_count), parent=self)
            return
        if not self._plan.items:
            messagebox.showinfo(tr("done"), tr("no_changes"), parent=self)
            return
        plan = list(self._plan.items)
        if not messagebox.askyesno(tr("confirm_title"), tr("confirm_rename", n=len(plan)), parent=self):
            return
        self._set_busy(True)
        self._cancel_event.clear()

        def progress(current: int, total: int) -> None:
            self._post(lambda: self.progress.set(current / total))

        def worker() -> None:
            try:
                result = execute_plan(plan, progress=progress, cancelled=self._cancel_event.is_set)
                history_error = None
                if result.ok:
                    try:
                        self.history.save(result.succeeded)
                    except OSError as exc:
                        history_error = str(exc)
                        self.logger.error("无法保存撤销记录：%s", exc)
                self._post(lambda: self._execute_done(result, history_error))
            except Exception as exc:
                self.logger.exception("执行重命名失败")
                self._post(lambda error=exc: self._background_error(error, reset_busy=True))

        threading.Thread(target=worker, name="rename-execute", daemon=True).start()

    def _execute_done(self, result, history_error: str | None = None) -> None:
        self._set_busy(False)
        if result.ok:
            message = tr("renamed", n=len(result.succeeded))
            if history_error:
                message += f"\n\n撤销记录保存失败：{history_error}"
            self.status_label.configure(text=tr("renamed", n=len(result.succeeded)), text_color=SUCCESS)
            messagebox.showinfo(tr("done"), message, parent=self)
        else:
            details = "\n".join(error.message for error in result.errors[:6])
            prefix = tr("rolled_back") if result.rolled_back else tr("rename_failed")
            self.status_label.configure(text=prefix, text_color=DANGER)
            messagebox.showerror(tr("error"), f"{prefix}\n\n{details}", parent=self)
        self.refresh()

    def undo(self) -> None:
        if self._busy:
            return
        if self.history.latest() is None:
            messagebox.showinfo(tr("done"), tr("no_undo"), parent=self)
            return
        if not messagebox.askyesno(tr("undo"), tr("undo_confirm"), parent=self):
            return
        self._set_busy(True)

        def worker() -> None:
            try:
                result = self.history.undo_latest()
                self._post(lambda: self._undo_done(result))
            except (HistoryError, OSError) as exc:
                self._post(lambda error=exc: self._background_error(error, reset_busy=True))

        threading.Thread(target=worker, name="rename-undo", daemon=True).start()

    def _undo_done(self, result) -> None:
        self._set_busy(False)
        if result.errors:
            messagebox.showerror(tr("error"), "\n".join(result.errors), parent=self)
        else:
            self.status_label.configure(text=tr("undone", n=result.restored), text_color=SUCCESS)
            messagebox.showinfo(tr("done"), tr("undone", n=result.restored), parent=self)
        self.refresh()

    def _set_busy(self, busy: bool) -> None:
        self._busy = busy
        self.run_button.configure(text=tr("cancel") if busy else tr("execute"), fg_color=DANGER if busy else ACCENT, hover_color="#B91C1C" if busy else ACCENT_HOVER)
        self.progress.set(0)

    def export_preview(self) -> None:
        if not self._display_files:
            messagebox.showwarning(tr("warning"), tr("no_files"), parent=self)
            return
        filename = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="rename-preview.csv", filetypes=[("CSV", "*.csv")])
        if not filename:
            return
        try:
            with open(filename, "w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow([tr("original_name"), tr("new_name"), tr("selected_header"), tr("size"), "Status"])
                for item in self._display_files:
                    preview = self._plan.previews.get(item.path) if self._plan else None
                    target = preview.new_name if preview else item.name
                    status = "; ".join(preview.errors) if preview else ""
                    writer.writerow([item.relative_path, target, "yes" if item.selected else "no", item.size, status])
        except OSError as exc:
            messagebox.showerror(tr("error"), str(exc), parent=self)
            return
        self.status_label.configure(text=tr("export_done"), text_color=SUCCESS)

    def _background_error(self, error: Exception, reset_busy: bool = False) -> None:
        if self._closing:
            return
        if reset_busy:
            self._set_busy(False)
        self.logger.error("后台任务错误：%s", error)
        self.status_label.configure(text=str(error), text_color=DANGER)
        messagebox.showerror(tr("error"), str(error), parent=self)

    def _on_close(self) -> None:
        self._closing = True
        if self._busy:
            self._cancel_event.set()
        try:
            geometry = self.geometry()
            if "x" in geometry:
                self.config.values["window_geometry"] = geometry
            self.config.save()
        except (OSError, tk.TclError):
            pass
        self.destroy()
