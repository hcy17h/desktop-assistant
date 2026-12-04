import os
import subprocess
import webbrowser
import ctypes


# ========== 应用名称 → 可执行命令映射 ==========
APP_MAP = {
    "记事本": "notepad.exe",
    "notepad": "notepad.exe",
    "计算器": "calc.exe",
    "calc": "calc.exe",
    "画图": "mspaint.exe",
    "mspaint": "mspaint.exe",
    "命令提示符": "cmd.exe",
    "cmd": "cmd.exe",
    "资源管理器": "explorer.exe",
    "explorer": "explorer.exe",
    "任务管理器": "taskmgr.exe",
    "控制面板": "control.exe",
    "control panel": "control.exe",
    "写字板": "write.exe",
    "wordpad": "write.exe",
    "截图工具": "SnippingTool.exe",
    "snipping": "SnippingTool.exe",
}


def open_app(app_name: str) -> str:
    """打开指定应用程序"""
    app_name_lower = app_name.strip().lower()
    exe = APP_MAP.get(app_name_lower)

    if exe:
        try:
            subprocess.Popen(exe)
            return f"已启动 {app_name}"
        except Exception as e:
            return f"无法启动 {app_name}：{e}"

    # 尝试直接作为命令运行
    try:
        subprocess.Popen(app_name)
        return f"已启动 {app_name}"
    except Exception:
        return f"未找到应用「{app_name}」，请确认名称是否正确。支持的应用：{', '.join(APP_MAP.keys())}"


def search_file(keyword: str, file_type: str = "") -> str:
    """在桌面上搜索文件"""
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    results = []

    try:
        for root, dirs, files in os.walk(desktop):
            for f in files:
                if keyword.lower() in f.lower():
                    if not file_type or f.lower().endswith(file_type.lower()):
                        full_path = os.path.join(root, f)
                        results.append(full_path)
    except Exception as e:
        return f"搜索出错：{e}"

    if not results:
        type_hint = f"（类型：{file_type}）" if file_type else ""
        return f"在桌面上未找到包含「{keyword}」的文件{type_hint}。"

    # 返回找到的文件列表
    lines = [f"找到 {len(results)} 个文件："]
    for path in results[:10]:
        lines.append(f"  📄 {path}")
    if len(results) > 10:
        lines.append(f"  ... 还有 {len(results) - 10} 个文件未显示")
    return "\n".join(lines)


def execute_action(parsed_intent: dict) -> str:
    """根据解析结果执行对应动作"""
    action = parsed_intent.get("action", "unknown")

    # ---- 打开应用 ----
    if action == "open_app":
        app_name = parsed_intent.get("app_name", "")
        if not app_name:
            return "❌ 请指定要打开的应用名称。"
        return open_app(app_name)

    # ---- 搜索文件 ----
    elif action == "search_file":
        keyword = parsed_intent.get("file_keyword", "")
        file_type = parsed_intent.get("file_type", "")
        if not keyword:
            return "❌ 请指定搜索关键词。"
        return search_file(keyword, file_type)

    # ---- 打开网页 / 搜索 ----
    elif action == "open_url":
        url = parsed_intent.get("url", "")
        keyword = parsed_intent.get("search_keyword", "")

        # ===== 调试：打印解析结果（确认后可删除） =====
        print(f"[DEBUG] open_url -> url={url}, keyword={keyword}")

        if keyword:
            search_url = f"https://www.baidu.com/s?wd={keyword}"
            print(f"[DEBUG] 打开搜索: {search_url}")
            webbrowser.open_new_tab(search_url)
            return f"✅ 已搜索「{keyword}」"
        elif url:
            print(f"[DEBUG] 打开网址: {url}")
            webbrowser.open_new_tab(url)
            return f"✅ 已打开 {url}"
        else:
            return "❌ 请指定网址或搜索关键词。"

    # ---- 系统控制 ----
    elif action == "system_control":
        command = parsed_intent.get("command", "")

        if command == "锁屏":
            ctypes.windll.user32.LockWorkStation()
            return "✅ 已锁屏"

        elif command == "关机":
            subprocess.run(["shutdown", "/s", "/t", "60"], capture_output=True)
            return "⚠️ 电脑将在60秒后关机。说「取消关机」可以撤销。"

        elif command == "取消关机":
            subprocess.run(["shutdown", "/a"], capture_output=True)
            return "✅ 已取消关机"

        elif command == "重启":
            subprocess.run(["shutdown", "/r", "/t", "60"], capture_output=True)
            return "⚠️ 电脑将在60秒后重启。说「取消重启」可以撤销。"

        elif command == "取消重启":
            subprocess.run(["shutdown", "/a"], capture_output=True)
            return "✅ 已取消重启"

        elif command == "音量加":
            ctypes.windll.user32.keybd_event(0xAF, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xAF, 0, 2, 0)
            return "✅ 音量已增加"

        elif command == "音量减":
            ctypes.windll.user32.keybd_event(0xAE, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xAE, 0, 2, 0)
            return "✅ 音量已减小"

        elif command == "静音":
            ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xAD, 0, 2, 0)
            return "✅ 已静音"

        elif command == "取消静音":
            ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xAD, 0, 2, 0)
            return "✅ 已取消静音"

        else:
            return f"❌ 不支持的系统命令：{command}"

    # ---- 对话 ----
    elif action == "chat":
        return parsed_intent.get("reply", "")

    # ---- 未知 ----
    elif action == "unknown":
        return parsed_intent.get("reply", "抱歉，我没能理解您的意思。")

    # ---- 文件操作 ----
    elif action == "file_operation":
        operation = parsed_intent.get("command", "")
        file_path = parsed_intent.get("file_keyword", "")
        destination = parsed_intent.get("url", "")

        # ===== 路径清洗：修复斜杠混用和多余空格 =====
        if file_path:
            file_path = file_path.replace("/", "\\")       # 统一为正斜杠
            file_path = file_path.strip()                   # 去首尾空格
            file_path = os.path.normpath(file_path)         # 规范化路径
        if destination:
            destination = destination.replace("/", "\\")
            destination = destination.strip()
            destination = os.path.normpath(destination)

        if not file_path:
            return "❌ 请指定要操作的文件路径。"

        file_path = os.path.expanduser(file_path)

        # --- 打开文件 ---
        if operation == "打开文件":
            if not os.path.exists(file_path):
                return f"❌ 文件不存在：{file_path}"
            try:
                os.startfile(file_path)
                return f"✅ 已打开 {file_path}"
            except Exception as e:
                return f"❌ 无法打开文件：{e}"

        # --- 删除文件 ---
        elif operation == "删除文件":
            if not os.path.exists(file_path):
                return f"❌ 文件不存在：{file_path}"
            try:
                # 移到回收站而非永久删除
                import send2trash
                send2trash.send2trash(file_path)
                return f"✅ 已将 {file_path} 移到回收站"
            except ImportError:
                # 如果没有 send2trash，用系统命令
                try:
                    subprocess.run(['cmd', '/c', 'del', '/q', file_path], shell=True)
                    return f"✅ 已删除 {file_path}"
                except Exception as e:
                    return f"❌ 删除失败：{e}"

        # --- 移动文件 ---
        elif operation == "移动文件":
            if not destination:
                return "❌ 请指定目标位置，比如「把桌面上的a.txt移到D盘」"
            if not os.path.exists(file_path):
                return f"❌ 源文件不存在：{file_path}"
            try:
                import shutil
                dest_dir = os.path.expanduser(destination)
                if os.path.isdir(dest_dir):
                    dest_path = os.path.join(dest_dir, os.path.basename(file_path))
                else:
                    dest_path = dest_dir
                shutil.move(file_path, dest_path)
                return f"✅ 已将 {file_path} 移动到 {dest_path}"
            except Exception as e:
                return f"❌ 移动失败：{e}"

        # --- 复制文件 ---
        elif operation == "复制文件":
            if not destination:
                return "❌ 请指定目标位置"
            if not os.path.exists(file_path):
                return f"❌ 源文件不存在：{file_path}"
            try:
                import shutil
                dest_dir = os.path.expanduser(destination)
                if os.path.isdir(dest_dir):
                    dest_path = os.path.join(dest_dir, os.path.basename(file_path))
                else:
                    dest_path = dest_dir
                shutil.copy2(file_path, dest_path)
                return f"✅ 已将 {file_path} 复制到 {dest_path}"
            except Exception as e:
                return f"❌ 复制失败：{e}"

        # --- 重命名 ---
        elif operation == "重命名":
            if not destination:
                return "❌ 请指定新文件名"
            if not os.path.exists(file_path):
                return f"❌ 文件不存在：{file_path}"
            try:
                parent_dir = os.path.dirname(file_path)
                new_path = os.path.join(parent_dir, destination)
                os.rename(file_path, new_path)
                return f"✅ 已重命名为 {new_path}"
            except Exception as e:
                return f"❌ 重命名失败：{e}"

        else:
            return f"❌ 不支持的文件操作：{operation}"

    # ---- 未知 ----
    elif action == "unknown":
        return parsed_intent.get("reply", "抱歉，我没有理解你的意思。")

    return "❌ 未知动作类型。"


