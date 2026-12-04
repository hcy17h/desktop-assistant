import sys
import threading
import os

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel, QSystemTrayIcon, QMenu,
    QAction, QScrollArea, QFrame
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon, QTextCursor, QColor, QPalette

from PIL import Image, ImageDraw
import pystray

from intent_parser import parse_intent
from action_executor import execute_action


# ========== LLM 工作线程 ==========
class LLMWorker(QThread):
    result_ready = pyqtSignal(str, dict)

    def __init__(self, user_input: str, history: list = None):
        super().__init__()
        self.user_input = user_input
        self.history = history

    def run(self):
        try:
            parsed = parse_intent(self.user_input, history=self.history)
            result = execute_action(parsed)
            action = parsed.get("action", "unknown")

            if action == "open_app":
                reply = f"🔧 {result}"
            elif action == "search_file":
                reply = f"📂 {result}"
            elif action == "open_url":
                reply = f"🌐 {result}"
            elif action == "system_control":
                reply = f"⚙️ {result}"
            elif action == "chat":
                reply = result
            elif action == "unknown":
                reply = f"🤔 {result}"
            else:
                reply = result

            self.result_ready.emit(reply, parsed)
        except Exception as e:
            self.result_ready.emit(f"❌ 出错了：{str(e)}", {"action": "unknown", "reply": str(e)})


# ========== 聊天气泡组件 ==========
class ChatBubble(QFrame):
    def __init__(self, text: str, is_user: bool, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.StyledPanel)
        self.setStyleSheet(
            f"""
            ChatBubble {{
                background-color: {'#DCF8C6' if is_user else '#FFFFFF'};
                border-radius: 12px;
                padding: 10px 14px;
                margin: 4px 0px;
                border: 1px solid {'#C8E6C9' if is_user else '#E0E0E0'};
            }}
            """
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        label = QLabel(text)
        label.setWordWrap(True)
        label.setFont(QFont("Microsoft YaHei", 10))
        label.setStyleSheet("background: transparent; border: none; color: #333;")
        layout.addWidget(label)


# ========== 主窗口 ==========
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🤖 桌面问答助手")
        self.setMinimumSize(500, 650)
        self.resize(520, 680)
        self.setWindowFlags(
            Qt.Window |
            Qt.WindowCloseButtonHint |
            Qt.WindowMinimizeButtonHint
        )

        self.setStyleSheet("""
            QMainWindow {
                background-color: #F5F5F5;
            }
        """)

        # 中心组件
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(8)

        # 标题
        title = QLabel("🤖 桌面问答助手")
        title.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #333; padding: 6px;")
        main_layout.addWidget(title)

        subtitle = QLabel("基于本地大模型 · 智能操控你的电脑")
        subtitle.setFont(QFont("Microsoft YaHei", 9))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #888;")
        main_layout.addWidget(subtitle)

        # 聊天显示区
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: 1px solid #DDD;
                border-radius: 10px;
                background-color: #FAFAFA;
            }
        """)

        self.chat_widget = QWidget()
        self.chat_layout = QVBoxLayout(self.chat_widget)
        self.chat_layout.setAlignment(Qt.AlignTop)
        self.chat_layout.setSpacing(6)
        self.chat_layout.addStretch()

        self.scroll_area.setWidget(self.chat_widget)
        main_layout.addWidget(self.scroll_area, stretch=1)

        # 输入区
        input_layout = QHBoxLayout()
        input_layout.setSpacing(8)

        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("输入指令，如：打开记事本 / 搜Python教程 / 锁屏...")
        self.input_box.setFont(QFont("Microsoft YaHei", 11))
        self.input_box.setStyleSheet("""
            QLineEdit {
                border: 2px solid #CCC;
                border-radius: 20px;
                padding: 10px 16px;
                background: white;
            }
            QLineEdit:focus {
                border-color: #4CAF50;
            }
        """)
        self.input_box.returnPressed.connect(self.send_message)

        self.send_btn = QPushButton("发送")
        self.send_btn.setFont(QFont("Microsoft YaHei", 11, QFont.Bold))
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #43A047;
            }
            QPushButton:pressed {
                background-color: #388E3C;
            }
            QPushButton:disabled {
                background-color: #BDBDBD;
            }
        """)
        self.send_btn.clicked.connect(self.send_message)

        input_layout.addWidget(self.input_box, stretch=1)
        input_layout.addWidget(self.send_btn)
        main_layout.addLayout(input_layout)

        # 快捷按钮
        quick_layout = QHBoxLayout()
        quick_layout.setSpacing(8)

        quick_btns = [
            ("📝 记事本", "打开记事本"),
            ("🌐 百度搜索", "百度搜索Python教程"),
            ("🔒 锁屏", "帮我锁屏"),
            ("💬 聊天", "今天心情不错，陪我聊聊天"),
        ]

        for label, cmd in quick_btns:
            btn = QPushButton(label)
            btn.setFont(QFont("Microsoft YaHei", 9))
            btn.setStyleSheet("""
                QPushButton {
                    background: white;
                    border: 1px solid #DDD;
                    border-radius: 15px;
                    padding: 6px 12px;
                    color: #555;
                }
                QPushButton:hover {
                    background: #E8F5E9;
                    border-color: #4CAF50;
                    color: #333;
                }
            """)
            btn.clicked.connect(lambda checked, c=cmd: self.quick_send(c))
            quick_layout.addWidget(btn)

        main_layout.addLayout(quick_layout)

        # 状态栏
        self.status_label = QLabel("✅ 就绪")
        self.status_label.setFont(QFont("Microsoft YaHei", 9))
        self.status_label.setStyleSheet("color: #888; padding: 4px;")
        main_layout.addWidget(self.status_label)

        # 工作线程引用
        self.worker = None

        # 对话历史（保留最近6轮，即12条消息）
        self.conversation_history = []

        # 系统托盘
        self.setup_tray()

        # 欢迎消息
        self.add_bubble("👋 你好！我是桌面助手，可以帮你打开应用、搜索文件、打开网页、控制系统，也可以陪你聊天。试试看吧！", is_user=False)

    # ========== 系统托盘 ==========
    def setup_tray(self):
        icon_image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(icon_image)
        draw.ellipse([8, 8, 56, 56], fill="#4CAF50")

        self.tray_icon = pystray.Icon(
            "desktop_assistant",
            icon_image,
            "桌面问答助手",
            menu=pystray.Menu(
                pystray.MenuItem("显示主窗口", self.show_window),
                pystray.MenuItem("退出", self.quit_app),
            )
        )

        self.tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
        self.tray_thread.start()

    def show_window(self, icon=None, item=None):
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def quit_app(self, icon=None, item=None):
        self.tray_icon.stop()
        QApplication.quit()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray_icon.notify("桌面助手已最小化到托盘", "双击托盘图标可重新打开")

    # ========== 消息处理 ==========
    def add_bubble(self, text: str, is_user: bool):
        bubble = ChatBubble(text, is_user)
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, bubble)
        QTimer.singleShot(50, self.scroll_to_bottom)

    def scroll_to_bottom(self):
        scrollbar = self.scroll_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def send_message(self):
        text = self.input_box.text().strip()
        if not text:
            return

        # 显示用户消息
        self.add_bubble(text, is_user=True)
        self.input_box.clear()

        # 用户消息加入对话历史
        self.conversation_history.append({"role": "user", "content": text})

        # 禁用输入
        self.input_box.setEnabled(False)
        self.send_btn.setEnabled(False)
        self.status_label.setText("⏳ 正在思考...")

        # 后台线程调用 LLM（传入对话历史）
        self.worker = LLMWorker(text, history=self.conversation_history)
        self.worker.result_ready.connect(self.on_result)
        self.worker.finished.connect(self.on_worker_done)
        self.worker.start()

    def quick_send(self, cmd: str):
        self.input_box.setText(cmd)
        self.send_message()

    def on_result(self, reply: str, parsed: dict = None):
        self.add_bubble(reply, is_user=False)
        self.status_label.setText("✅ 就绪")

        # 助手回复加入对话历史
        if parsed:
            self.conversation_history.append({"role": "assistant", "content": parsed.get("reply", reply)})
            # 只保留最近12条（6轮对话）
            if len(self.conversation_history) > 12:
                self.conversation_history = self.conversation_history[-12:]

    def on_worker_done(self):
        self.input_box.setEnabled(True)
        self.send_btn.setEnabled(True)
        self.input_box.setFocus()


# ========== 启动 ==========
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())