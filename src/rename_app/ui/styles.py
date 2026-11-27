"""CustomTkinter 的统一配色与控件样式。"""

from __future__ import annotations

from tkinter import ttk

import customtkinter as ctk

ACCENT = "#2563EB"
ACCENT_HOVER = "#1D4ED8"
SUCCESS = "#16A34A"
DANGER = "#DC2626"


def font(size: int = 11, bold: bool = False, family: str = "Microsoft YaHei UI") -> tuple:
    return (family, size, "bold" if bold else "normal")


def configure_tree(style: ttk.Style, size: int, family: str) -> None:
    style.theme_use("clam")
    dark = ctk.get_appearance_mode() == "Dark"
    colors = {
        "background": "#18202E" if dark else "#FFFFFF",
        "foreground": "#E5E7EB" if dark else "#172033",
        "field": "#18202E" if dark else "#FFFFFF",
        "heading": "#222C3D" if dark else "#EEF2F7",
        "selected": "#1E4F91" if dark else "#D8E7FF",
    }
    style.configure(
        "Rename.Treeview", background=colors["background"], foreground=colors["foreground"],
        fieldbackground=colors["field"], rowheight=max(28, size * 2 + 7), borderwidth=0,
        font=(family, size),
    )
    style.map("Rename.Treeview", background=[("selected", colors["selected"])])
    style.configure(
        "Rename.Treeview.Heading", background=colors["heading"], foreground=colors["foreground"],
        font=(family, size, "bold"), relief="flat", padding=(8, 7),
    )
    style.map("Rename.Treeview.Heading", background=[("active", colors["selected"])])


def secondary_button(parent, **kwargs) -> ctk.CTkButton:
    options = {"fg_color": ("#E2E8F0", "#303B4E"), "hover_color": ("#CBD5E1", "#3B4A61"),
               "text_color": ("#1E293B", "#F1F5F9"), **kwargs}
    return ctk.CTkButton(parent, **options)
