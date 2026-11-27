"""轻量级本地化：四语言、无运行时网络或转换依赖。"""

from __future__ import annotations

from typing import Any

LANGUAGES = {"zh-CN": "简体中文", "zh-TW": "繁體中文", "en": "English", "ja": "日本語"}
FONT_FAMILIES = ["Microsoft YaHei UI", "Segoe UI", "Yu Gothic UI", "DengXian", "SimSun", "Arial", "Consolas"]

_ZH = {
    "app_title": "Rename 批量重命名", "subtitle": "清晰预览，安全执行，随时撤销",
    "choose_folder": "选择文件夹", "folder_placeholder": "输入或选择要整理的文件目录", "browse": "浏览…", "open": "打开目录",
    "refresh": "刷新", "settings": "设置", "help": "帮助", "search": "筛选文件名", "extension_filter": "扩展名，如 jpg, png",
    "include_subfolders": "包含子文件夹", "include_hidden": "包含隐藏文件", "ready": "就绪",
    "no_folder": "请先选择一个有效的文件夹", "scanning": "正在扫描文件…", "files_found": "共 {n} 个文件",
    "selected_changed": "已选 {selected} 个 · 将修改 {changed} 个 · 问题 {errors} 个", "no_files": "没有符合筛选条件的文件",
    "select_all": "全选", "select_none": "全不选", "invert": "反选", "selected_header": "选择",
    "original_name": "原文件名", "new_name": "新文件名 / 状态", "size": "大小", "modified": "修改时间",
    "rules": "重命名规则", "rules_hint": "规则自上而下依次应用", "add": "添加", "edit": "编辑", "duplicate": "复制",
    "delete": "删除", "clear": "清空", "up": "上移", "down": "下移", "empty_rules": "尚未添加规则\n点击“添加”开始",
    "keep_extensions": "保留扩展名", "auto_resolve": "自动解决重名", "sort_by": "排序", "sort_name": "名称",
    "sort_mtime": "修改时间", "sort_size": "大小", "descending": "降序", "preset": "规则预设", "load": "应用",
    "save": "保存", "import": "导入", "export": "导出", "export_preview": "导出预览", "undo": "撤销上次操作",
    "execute": "执行重命名", "running": "正在处理…", "cancel": "取消", "confirm": "确定", "close": "关闭",
    "confirm_title": "确认重命名", "confirm_rename": "即将重命名 {n} 个文件。执行前会再次检查冲突。\n\n是否继续？",
    "done": "完成", "error": "错误", "warning": "提示", "no_selection": "请至少选择一个文件", "no_rules": "请至少添加一条重命名规则",
    "no_changes": "当前规则不会产生任何文件名变化", "invalid_preview": "预览中存在 {n} 个问题，请先修正标红项目",
    "renamed": "已成功重命名 {n} 个文件", "rename_failed": "操作未完成", "rolled_back": "检测到错误，已回滚本批次操作",
    "no_undo": "没有可撤销的记录", "undo_confirm": "将最近一次操作涉及的全部文件恢复为原名称。是否继续？", "undone": "已恢复 {n} 个文件",
    "export_done": "预览已导出", "select_rule": "请先选择一条规则", "clear_rules_confirm": "确定清空全部规则吗？",
    "rule_type": "规则类型", "add_rule": "添加规则", "edit_rule": "编辑规则", "content": "文本内容", "insert_pos": "插入位置（从 0 开始）",
    "insert_content": "插入内容", "find": "查找内容", "replace_with": "替换为（留空表示删除）", "use_regex": "使用正则表达式",
    "chars_to_remove": "要删除的字符", "char_count": "字符数量", "case_mode": "转换方式", "upper": "全部大写", "lower": "全部小写",
    "title_case": "单词首字母大写", "capitalize": "仅首字母大写", "index_start": "起始序号", "index_step": "步长", "index_digits": "序号位数",
    "position": "位置", "prefix_position": "名称前", "suffix_position": "名称后", "replace_position": "替换整个名称",
    "time_source": "时间来源", "now": "当前时间", "mtime": "文件修改时间", "ctime": "文件创建时间", "atime": "文件访问时间",
    "date_fmt": "日期格式，如 %Y%m%d_%H%M%S", "new_ext": "新扩展名（留空表示删除）",
    "rule.prefix": "添加前缀", "rule.suffix": "添加后缀", "rule.insert_at": "指定位置插入", "rule.replace": "查找替换",
    "rule.remove_chars": "删除指定字符", "rule.strip_digits": "删除数字", "rule.strip_letters": "删除英文字母", "rule.strip_symbols": "删除符号",
    "rule.truncate_start": "删除开头 N 个字符", "rule.truncate_end": "删除结尾 N 个字符", "rule.keep_start": "仅保留开头 N 个字符",
    "rule.keep_end": "仅保留结尾 N 个字符", "rule.case": "大小写转换", "rule.index": "插入序号", "rule.datetime": "日期时间",
    "rule.replace_ext": "替换 / 删除扩展名", "rule.clear": "清空文件名",
    "appearance": "外观", "theme": "主题", "system": "跟随系统", "dark": "深色", "light": "浅色", "language": "界面语言",
    "font": "字体", "font_size": "字号", "storage": "数据与历史", "history_info": "撤销记录：{count} 条，{size:.2f} MB",
    "clear_history": "清理撤销记录", "open_data": "打开数据目录", "history_cleared": "已清理 {n} 条撤销记录", "clear_history_confirm": "清理后将无法撤销历史操作，是否继续？",
    "about": "关于", "repository": "项目主页", "preset_name": "预设名称", "preset_saved": "预设已保存", "preset_loaded": "已应用预设",
    "preset_delete": "删除预设", "preset_delete_confirm": "确定删除预设“{name}”吗？", "no_preset": "请先保存或选择一个预设",
    "help_text": "快速上手\n\n1. 选择需要整理的文件夹，可按名称和扩展名筛选。\n2. 添加一条或多条规则；规则按列表顺序执行。\n3. 在列表中检查新文件名。红色项目存在错误，不能直接执行。\n4. 点击“执行重命名”。失败时程序会尝试回滚整个批次。\n5. 如需恢复，点击“撤销上次操作”。\n\n快捷键\n\nCtrl+O：选择文件夹    F5：刷新    Ctrl+A：全选\nCtrl+Enter：执行    Ctrl+Z：撤销    Delete：删除所选规则\n\n安全说明\n\n程序不会修改文件内容。执行前会检查源文件、目标文件和重名冲突。请勿在操作期间用其他程序同时重命名同一批文件。撤销记录保存在用户数据目录，不会写入安装目录。",
}

_EN = {
    "app_title": "Rename Batch Renamer", "subtitle": "Preview clearly, apply safely, undo anytime",
    "choose_folder": "Choose folder", "folder_placeholder": "Enter or choose a folder to organize", "browse": "Browse…", "open": "Open folder",
    "refresh": "Refresh", "settings": "Settings", "help": "Help", "search": "Filter file names", "extension_filter": "Extensions, e.g. jpg, png",
    "include_subfolders": "Include subfolders", "include_hidden": "Include hidden files", "ready": "Ready",
    "no_folder": "Choose a valid folder first", "scanning": "Scanning files…", "files_found": "{n} files found",
    "selected_changed": "{selected} selected · {changed} changes · {errors} issues", "no_files": "No files match the current filters",
    "select_all": "Select all", "select_none": "Select none", "invert": "Invert", "selected_header": "Select",
    "original_name": "Current name", "new_name": "New name / status", "size": "Size", "modified": "Modified",
    "rules": "Rename rules", "rules_hint": "Rules are applied from top to bottom", "add": "Add", "edit": "Edit", "duplicate": "Duplicate",
    "delete": "Delete", "clear": "Clear", "up": "Up", "down": "Down", "empty_rules": "No rules yet\nClick Add to get started",
    "keep_extensions": "Keep extensions", "auto_resolve": "Resolve name conflicts", "sort_by": "Sort", "sort_name": "Name",
    "sort_mtime": "Modified", "sort_size": "Size", "descending": "Descending", "preset": "Rule presets", "load": "Apply",
    "save": "Save", "import": "Import", "export": "Export", "export_preview": "Export preview", "undo": "Undo last operation",
    "execute": "Apply rename", "running": "Working…", "cancel": "Cancel", "confirm": "OK", "close": "Close",
    "confirm_title": "Confirm rename", "confirm_rename": "{n} files will be renamed. Conflicts are checked again before applying.\n\nContinue?",
    "done": "Done", "error": "Error", "warning": "Notice", "no_selection": "Select at least one file", "no_rules": "Add at least one rename rule",
    "no_changes": "The current rules do not change any names", "invalid_preview": "The preview contains {n} issues. Fix the highlighted items first",
    "renamed": "Successfully renamed {n} files", "rename_failed": "Operation not completed", "rolled_back": "An error occurred; this batch was rolled back",
    "no_undo": "There is nothing to undo", "undo_confirm": "Restore all files from the latest operation to their original names. Continue?", "undone": "Restored {n} files",
    "export_done": "Preview exported", "select_rule": "Select a rule first", "clear_rules_confirm": "Clear all rules?",
    "rule_type": "Rule type", "add_rule": "Add rule", "edit_rule": "Edit rule", "content": "Text", "insert_pos": "Insert position (zero-based)",
    "insert_content": "Text to insert", "find": "Find", "replace_with": "Replace with (empty to delete)", "use_regex": "Use regular expression",
    "chars_to_remove": "Characters to remove", "char_count": "Character count", "case_mode": "Mode", "upper": "UPPERCASE", "lower": "lowercase",
    "title_case": "Title Case", "capitalize": "Capitalize first letter", "index_start": "Start", "index_step": "Step", "index_digits": "Digits",
    "position": "Position", "prefix_position": "Before name", "suffix_position": "After name", "replace_position": "Replace entire name",
    "time_source": "Time source", "now": "Current time", "mtime": "File modified", "ctime": "File created", "atime": "File accessed",
    "date_fmt": "Date format, e.g. %Y%m%d_%H%M%S", "new_ext": "New extension (empty to remove)",
    "rule.prefix": "Add prefix", "rule.suffix": "Add suffix", "rule.insert_at": "Insert at position", "rule.replace": "Find and replace",
    "rule.remove_chars": "Remove characters", "rule.strip_digits": "Remove digits", "rule.strip_letters": "Remove Latin letters", "rule.strip_symbols": "Remove symbols",
    "rule.truncate_start": "Remove first N characters", "rule.truncate_end": "Remove last N characters", "rule.keep_start": "Keep first N characters",
    "rule.keep_end": "Keep last N characters", "rule.case": "Change case", "rule.index": "Insert sequence", "rule.datetime": "Date and time",
    "rule.replace_ext": "Change / remove extension", "rule.clear": "Clear file name",
    "appearance": "Appearance", "theme": "Theme", "system": "System", "dark": "Dark", "light": "Light", "language": "Language",
    "font": "Font", "font_size": "Font size", "storage": "Data and history", "history_info": "Undo history: {count} entries, {size:.2f} MB",
    "clear_history": "Clear undo history", "open_data": "Open data folder", "history_cleared": "Cleared {n} undo entries", "clear_history_confirm": "Past operations can no longer be undone. Continue?",
    "about": "About", "repository": "Project homepage", "preset_name": "Preset name", "preset_saved": "Preset saved", "preset_loaded": "Preset applied",
    "preset_delete": "Delete preset", "preset_delete_confirm": "Delete preset “{name}”?", "no_preset": "Save or select a preset first",
    "help_text": "Quick start\n\n1. Choose a folder and optionally filter by name or extension.\n2. Add one or more rules. They run from top to bottom.\n3. Review new names. Red rows contain errors and block execution.\n4. Click Apply rename. The batch is rolled back when possible if an error occurs.\n5. Use Undo last operation to restore the latest batch.\n\nShortcuts\n\nCtrl+O: Choose folder    F5: Refresh    Ctrl+A: Select all\nCtrl+Enter: Apply    Ctrl+Z: Undo    Delete: Delete selected rule\n\nSafety\n\nFile contents are never changed. Sources, destinations and conflicts are checked before applying. Do not rename the same files in another program during an operation. Settings and undo history are stored outside the installation folder.",
}

# 繁体中文与日语覆盖常用界面；未列出的高级规则参数会回退到语义一致的英文/中文。
_ZH_TW = {
    "app_title": "Rename 批次重新命名", "subtitle": "清楚預覽，安全執行，隨時復原", "choose_folder": "選擇資料夾",
    "folder_placeholder": "輸入或選擇要整理的檔案目錄", "browse": "瀏覽…", "open": "開啟目錄", "refresh": "重新整理",
    "settings": "設定", "help": "說明", "search": "篩選檔案名稱", "extension_filter": "副檔名，如 jpg, png",
    "include_subfolders": "包含子資料夾", "include_hidden": "包含隱藏檔案", "ready": "就緒", "no_folder": "請先選擇有效的資料夾",
    "scanning": "正在掃描檔案…", "files_found": "共 {n} 個檔案", "selected_changed": "已選 {selected} 個 · 將修改 {changed} 個 · 問題 {errors} 個",
    "no_files": "沒有符合篩選條件的檔案", "select_all": "全選", "select_none": "全不選", "invert": "反選", "selected_header": "選擇",
    "original_name": "原檔案名稱", "new_name": "新檔案名稱 / 狀態", "size": "大小", "modified": "修改時間", "rules": "重新命名規則",
    "rules_hint": "規則由上而下依序套用", "add": "新增", "edit": "編輯", "duplicate": "複製", "delete": "刪除", "clear": "清空",
    "up": "上移", "down": "下移", "empty_rules": "尚未新增規則\n點擊「新增」開始", "keep_extensions": "保留副檔名", "auto_resolve": "自動解決同名",
    "sort_by": "排序", "sort_name": "名稱", "sort_mtime": "修改時間", "sort_size": "大小", "descending": "降冪", "preset": "規則預設",
    "load": "套用", "save": "儲存", "import": "匯入", "export": "匯出", "export_preview": "匯出預覽", "undo": "復原上次操作",
    "execute": "執行重新命名", "running": "正在處理…", "cancel": "取消", "confirm": "確定", "close": "關閉", "confirm_title": "確認重新命名",
    "confirm_rename": "即將重新命名 {n} 個檔案。執行前會再次檢查衝突。\n\n是否繼續？", "done": "完成", "error": "錯誤", "warning": "提示",
    "no_selection": "請至少選擇一個檔案", "no_rules": "請至少新增一條重新命名規則", "no_changes": "目前規則不會產生任何檔案名稱變化",
    "invalid_preview": "預覽中存在 {n} 個問題，請先修正標紅項目", "renamed": "已成功重新命名 {n} 個檔案", "rename_failed": "操作未完成",
    "rolled_back": "偵測到錯誤，已復原本批次操作", "no_undo": "沒有可復原的記錄", "undo_confirm": "將最近一次操作涉及的全部檔案恢復為原名稱。是否繼續？",
    "undone": "已恢復 {n} 個檔案", "export_done": "預覽已匯出", "select_rule": "請先選擇一條規則", "clear_rules_confirm": "確定清空全部規則嗎？",
    "appearance": "外觀", "theme": "主題", "system": "跟隨系統", "dark": "深色", "light": "淺色", "language": "介面語言", "font": "字型",
    "font_size": "字級", "storage": "資料與歷史", "history_info": "復原記錄：{count} 條，{size:.2f} MB", "clear_history": "清理復原記錄",
    "open_data": "開啟資料目錄", "history_cleared": "已清理 {n} 條復原記錄", "clear_history_confirm": "清理後將無法復原歷史操作，是否繼續？",
    "about": "關於", "repository": "專案首頁", "preset_name": "預設名稱", "preset_saved": "預設已儲存", "preset_loaded": "已套用預設",
    "preset_delete": "刪除預設", "preset_delete_confirm": "確定刪除預設「{name}」嗎？", "no_preset": "請先儲存或選擇一個預設",
}
_JA = {
    "app_title": "Rename 一括リネーム", "subtitle": "明確なプレビュー、安全な実行、いつでも元に戻せます", "choose_folder": "フォルダーを選択",
    "folder_placeholder": "整理するフォルダーを入力または選択", "browse": "参照…", "open": "フォルダーを開く", "refresh": "更新",
    "settings": "設定", "help": "ヘルプ", "search": "ファイル名を絞り込む", "extension_filter": "拡張子（例：jpg, png）",
    "include_subfolders": "サブフォルダーを含む", "include_hidden": "隠しファイルを含む", "ready": "準備完了", "no_folder": "有効なフォルダーを選択してください",
    "scanning": "ファイルをスキャン中…", "files_found": "{n} 個のファイル", "selected_changed": "{selected} 個選択 · {changed} 個変更 · 問題 {errors} 個",
    "no_files": "条件に一致するファイルがありません", "select_all": "すべて選択", "select_none": "選択解除", "invert": "選択を反転", "selected_header": "選択",
    "original_name": "現在の名前", "new_name": "新しい名前 / 状態", "size": "サイズ", "modified": "更新日時", "rules": "リネームルール",
    "rules_hint": "ルールは上から順に適用されます", "add": "追加", "edit": "編集", "duplicate": "複製", "delete": "削除", "clear": "クリア",
    "up": "上へ", "down": "下へ", "empty_rules": "ルールがありません\n「追加」をクリックしてください", "keep_extensions": "拡張子を保持", "auto_resolve": "同名を自動解決",
    "sort_by": "並び順", "sort_name": "名前", "sort_mtime": "更新日時", "sort_size": "サイズ", "descending": "降順", "preset": "ルールプリセット",
    "load": "適用", "save": "保存", "import": "インポート", "export": "エクスポート", "export_preview": "プレビューを出力", "undo": "前回の操作を元に戻す",
    "execute": "リネームを実行", "running": "処理中…", "cancel": "キャンセル", "confirm": "OK", "close": "閉じる", "confirm_title": "リネームの確認",
    "confirm_rename": "{n} 個のファイル名を変更します。実行前に競合を再確認します。\n\n続行しますか？", "done": "完了", "error": "エラー", "warning": "確認",
    "no_selection": "ファイルを少なくとも 1 つ選択してください", "no_rules": "リネームルールを追加してください", "no_changes": "現在のルールでは名前が変わりません",
    "invalid_preview": "プレビューに {n} 件の問題があります。赤い項目を修正してください", "renamed": "{n} 個のファイル名を変更しました", "rename_failed": "操作は完了しませんでした",
    "rolled_back": "エラーが発生したため、このバッチをロールバックしました", "no_undo": "元に戻せる記録がありません", "undo_confirm": "前回の操作ですべてのファイルを元の名前に復元します。続行しますか？",
    "undone": "{n} 個のファイルを復元しました", "export_done": "プレビューを出力しました", "select_rule": "ルールを選択してください", "clear_rules_confirm": "すべてのルールをクリアしますか？",
    "appearance": "外観", "theme": "テーマ", "system": "システム", "dark": "ダーク", "light": "ライト", "language": "表示言語", "font": "フォント",
    "font_size": "文字サイズ", "storage": "データと履歴", "history_info": "復元履歴：{count} 件、{size:.2f} MB", "clear_history": "復元履歴を消去",
    "open_data": "データフォルダーを開く", "history_cleared": "{n} 件の復元履歴を消去しました", "clear_history_confirm": "過去の操作を元に戻せなくなります。続行しますか？",
    "about": "情報", "repository": "プロジェクトページ", "preset_name": "プリセット名", "preset_saved": "プリセットを保存しました", "preset_loaded": "プリセットを適用しました",
    "preset_delete": "プリセットを削除", "preset_delete_confirm": "プリセット「{name}」を削除しますか？", "no_preset": "プリセットを保存または選択してください",
}

_TRANSLATIONS = {"zh-CN": _ZH, "zh-TW": {**_ZH, **_ZH_TW}, "en": {**_ZH, **_EN}, "ja": {**_ZH, **_JA}}
_current = "zh-CN"


def set_language(code: str) -> None:
    global _current
    _current = code if code in LANGUAGES else "zh-CN"


def get_language() -> str:
    return _current


def tr(key: str, **values: Any) -> str:
    text = _TRANSLATIONS[_current].get(key, _EN.get(key, key))
    try:
        return text.format(**values) if values else text
    except (KeyError, ValueError):
        return text


def rule_summary(rule: dict) -> str:
    kind = rule.get("type", "")
    label = tr(f"rule.{kind}")
    if kind in {"prefix", "suffix", "remove_chars"}:
        return f"{label}：{rule.get('text', '')}"
    if kind == "insert_at":
        return f"{label}：{rule.get('pos', 0)} → {rule.get('text', '')}"
    if kind == "replace":
        return f"{label}：{rule.get('find', '')} → {rule.get('replace', '')}"
    if kind in {"truncate_start", "truncate_end", "keep_start", "keep_end"}:
        return f"{label}：{rule.get('count', 0)}"
    if kind == "case":
        return f"{label}：{tr(str(rule.get('mode', 'upper')))}"
    if kind == "index":
        return f"{label}：{rule.get('start', 1)} / +{rule.get('step', 1)} / {rule.get('digits', 3)}"
    if kind == "datetime":
        return f"{label}：{rule.get('fmt', '%Y%m%d')}"
    if kind == "replace_ext":
        return f"{label}：{rule.get('ext', '') or '∅'}"
    return label
