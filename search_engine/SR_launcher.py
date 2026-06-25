import os
import sys
import subprocess
import keyboard
import json

from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QLineEdit,
    QLabel,
    QFrame,
    QScrollArea,
    QGraphicsDropShadowEffect,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QSystemTrayIcon,
    QMenu
    )

from PyQt6.QtCore import (
    Qt,
    pyqtSignal,
    QTimer
)
from PyQt6.QtWidgets import QHBoxLayout
from search_engine import search
from PyQt6.QtGui import (
    QAction,
    QIcon
)

class SpiderLauncher(QWidget):
    show_requested = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.show_requested.connect(
            self.show_launcher
        )
        self.old_pos = None

        self.current_results = []

        self.search_timer = QTimer()

        self.search_timer.setSingleShot(
            True
        )

        self.search_timer.timeout.connect(
            self.perform_search
        )


        self.setup_ui()
        self.selected_index = -1
        self.result_cards = []
        self.setup_tray()
        self.first_run_setup()
        
    def show_launcher(self):

        self.show()

        self.raise_()

        self.activateWindow()

        self.search_bar.setFocus()

    def schedule_search(
        self,
        text
    ):

        text = text.strip()

        if len(text) < 2:
            return

        self.search_timer.start(
            250
        )

    def setup_ui(self):

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.resize(850, 80)

        layout = QVBoxLayout()
     
        # Search Bar
        self.search_bar = QLineEdit()
        self.search_bar.textChanged.connect(
            self.schedule_search
        )

        self.search_bar.setPlaceholderText(
            "⌕ Search anything..."
        )

        shadow = QGraphicsDropShadowEffect()

        shadow.setBlurRadius(50)
        shadow.setOffset(0, 10)

        self.search_bar.setGraphicsEffect(
            shadow
        )

        self.settings_btn = QPushButton("⚙")

        self.settings_btn.clicked.connect(
            self.add_folder
        )

        # Results
        self.results_area = QScrollArea()

        self.results_area.setWidgetResizable(True)

        self.results_area.hide()

        self.results_container = QWidget()

        self.results_layout = QVBoxLayout()

        self.results_container.setLayout(
            self.results_layout
        )

        self.results_area.setWidget(
            self.results_container
        )

        search_layout = QHBoxLayout()

        search_layout.addWidget(
            self.search_bar
        )

        search_layout.addWidget(
            self.settings_btn
        )

        layout.addLayout(
            search_layout
        )

        layout.addWidget(
            self.results_area
        )

        self.setLayout(layout)

        # Enter Key Search
        self.search_bar.returnPressed.connect(
            self.perform_search
        )

        self.setStyleSheet("""

            QWidget{
                background: transparent;
            }

            QPushButton{

                background:
                    rgba(255,255,255,8);

                color:white;

                border:
                    1px solid rgba(255,255,255,10);

                border-radius:12px;

                padding:8px;

                font-size:12px;
            }

            QPushButton:hover{

                background:
                    rgba(255,255,255,20);
            }

            QLineEdit{

                background:
                    rgba(25,25,25,120);

                color: white;

                border:
                    1px solid rgba(255,255,255,10);

                border-radius: 20px;

                padding: 18px;

                font-size: 16px;

                font-family: Segoe UI;
            }

        """)

    def setup_tray(self):

        self.tray = QSystemTrayIcon(self)

        self.tray.setIcon(
            self.style().standardIcon(
                self.style().StandardPixmap.SP_ComputerIcon
            )
        )

        tray_menu = QMenu()

        show_action = QAction(
            "Show SpideR",
            self
        )

        quit_action = QAction(
            "Quit",
            self
        )

        show_action.triggered.connect(
            self.show_launcher
        )

        quit_action.triggered.connect(
            QApplication.quit
        )

        tray_menu.addAction(
            show_action
        )

        tray_menu.addAction(
            quit_action
        )

        self.tray.setContextMenu(
            tray_menu
        )

        self.tray.activated.connect(
            self.tray_clicked
        )

        self.tray.show()

    def tray_clicked(
        self,
        reason
    ):

        if (
            reason ==
            QSystemTrayIcon.ActivationReason.DoubleClick
        ):

            self.show_launcher()

    def perform_search(self):

        query = self.search_bar.text().strip()

        if len(query) < 2:

            self.clear_cards()

            self.results_area.hide()

            self.resize(
                850,
                80
            )

            return

        self.clear_cards()

        loading = QLabel("🔍 Searching...")
        loading.setStyleSheet("""
            color:white;
            font-size:18px;
        """)

        self.results_layout.addWidget(loading)

        QApplication.processEvents()

        data = search(query)

        loading.deleteLater()

        self.result_cards.clear()
        self.selected_index = -1

        self.results_area.show()

        self.resize(
            850,
            500
        )

        self.results_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.results_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        

        file_results = data["filename_results"]

        content_results = data["content_results"]

        if file_results:

            header = QLabel("📁 FILE MATCHES")

            header.setStyleSheet("""
                color:white;
                font-size:18px;
                font-weight:bold;
            """)

            self.results_layout.addWidget(header)

            for result in file_results:

                card = self.create_card(
                    result["file"],
                    result["snippet"],
                    result["path"]
                )

                self.result_cards.append(card)

                self.results_layout.addWidget(card)

        if content_results:

            header = QLabel("📄 CONTENT MATCHES")

            header.setStyleSheet("""
                color:white;
                font-size:18px;
                font-weight:bold;
            """)

            self.results_layout.addWidget(header)

            for result in content_results:

                card = self.create_card(
                    result["file"],
                    result["snippet"],
                    result["path"]
                )

                self.result_cards.append(card)

                self.results_layout.addWidget(card)

        if not file_results and not content_results:

            header = QLabel("No results found.")

            header.setStyleSheet("""
                color:white;
                font-size:16px;
            """)

            self.results_layout.addWidget(header)
           
    def first_run_setup(self):

        try:

            with open(
                "folders.json",
                "r"
            ) as f:

                data = json.load(f)

        except:

            data = {
                "folders": []
            }

        if data["folders"]:
            return

        QMessageBox.information(
            self,
            "Welcome to SpideR",
            "No folders are configured.\n\nPlease select a folder to index."
        )

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Folder To Index"
        )

        if not folder:
            return

        data["folders"].append(folder)

        with open(
            "folders.json",
            "w"
        ) as f:

            json.dump(
                data,
                f,
                indent=4
            )

        subprocess.run(
            ["python", "indexer.py"]
        )

        QMessageBox.information(
            self,
            "SpideR",
            "Folder indexed successfully."
        )

    def create_card(
        self,
        title,
        snippet,
        path
    ):

        card = QFrame()

        card.setStyleSheet("""
            QFrame{
                background:
                    rgba(30,30,30,180);

                border:
                    1px solid rgba(255,255,255,25);

                border-radius:18px;
            }
        """)

        card_layout = QVBoxLayout()

        card_layout.setContentsMargins(
            15,
            15,
            15,
            15
        )

        card_layout.setSpacing(10)

        ext = os.path.splitext(title)[1].lower()

        icon = "📄"

        if ext == ".pdf":
            icon = "📕"

        elif ext == ".docx":
            icon = "📝"

        elif ext in [".py", ".js", ".html", ".css"]:
            icon = "💻"

        elif ext in [".xlsx", ".csv"]:
            icon = "📊"

        title_label = QLabel(
            f"{icon} {title}"
        )

        title_label.setStyleSheet("""
            color:white;
            font-size:16px;
            font-weight:bold;
        """)

        card_layout.addWidget(
            title_label
        )

        if snippet:

            snippet_label = QLabel(
                snippet
            )

            snippet_label.setWordWrap(True)

            snippet_label.setStyleSheet("""
                color:#cccccc;
                font-size:13px;
            """)

            card_layout.addWidget(
                snippet_label
            )

        path_label = QLabel(path)

        path_label.setWordWrap(True)

        path_label.setStyleSheet("""
            color:#888888;
            font-size:11px;
        """)

        card_layout.addWidget(
            path_label
        )

        button_layout = QHBoxLayout()

        open_btn = QPushButton(
            "Open File"
        )

        location_btn = QPushButton(
            "Open Location"
        )

        open_btn.clicked.connect(
            lambda: os.startfile(path)
        )

        location_btn.clicked.connect(
            lambda: subprocess.Popen(
                f'explorer /select,"{path}"'
            )
        )

        button_layout.addWidget(
            open_btn
        )

        button_layout.addWidget(
            location_btn
        )

        card_layout.addLayout(
            button_layout
        )

        card.setLayout(
            card_layout
        )

        card.file_path = path

        return card  

    def add_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Folder To Index"
        )

        if not folder:
            return

        try:

            with open(
                "folders.json",
                "r"
            ) as f:

                data = json.load(f)

        except:

            data = {
                "folders": []
            }

        if folder not in data["folders"]:

            data["folders"].append(folder)

            with open(
                "folders.json",
                "w"
            ) as f:

                json.dump(
                    data,
                    f,
                    indent=4
                )

            QMessageBox.information(
                self,
                "SpideR",
                "Folder added.\nRebuild index next."
            )

    def highlight_card(self):

        for card in self.result_cards:

            card.setStyleSheet("""
                QFrame{
                    background: rgba(30,30,30,180);
                    border: 1px solid rgba(255,255,255,25);
                    border-radius:18px;
                }
            """)

        if (
            0 <= self.selected_index <
            len(self.result_cards)
        ):

            self.result_cards[
                self.selected_index
            ].setStyleSheet("""
                QFrame{
                    background: rgba(70,70,70,220);
                    border: 2px solid rgba(255,255,255,120);
                    border-radius:18px;
                }
            """)

    def closeEvent(
        self,
        event
    ):

        event.ignore()

        self.hide()

        self.tray.showMessage(
            "SpideR",
            "Still running in the system tray"
        )

    def clear_cards(self):

        while self.results_layout.count():

            item = self.results_layout.takeAt(0)

            widget = item.widget()

            if widget:
                widget.deleteLater()

    def keyPressEvent(self, event):

        if event.key() == Qt.Key.Key_Escape:

            self.hide()

            self.search_bar.setFocus()

        elif event.key() == Qt.Key.Key_Down:

            if self.result_cards:

                self.selected_index = min(
                    self.selected_index + 1,
                    len(self.result_cards) - 1
                )

                self.highlight_card()

        elif event.key() == Qt.Key.Key_Up:

            if self.result_cards:

                self.selected_index = max(
                    self.selected_index - 1,
                    0
                )

                self.highlight_card()

        elif event.key() == Qt.Key.Key_Return:

            if (
                0 <= self.selected_index <
                len(self.result_cards)
            ):

                os.startfile(
                    self.result_cards[
                        self.selected_index
                    ].file_path
                )

        else:

            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):

        if (
            self.old_pos
            and event.buttons() == Qt.MouseButton.LeftButton
        ):

            delta = (
                event.globalPosition().toPoint()
                - self.old_pos
            )

            self.move(
                self.x() + delta.x(),
                self.y() + delta.y()
            )

            self.old_pos = (
                event.globalPosition().toPoint()
            )

    def mouseReleaseEvent(self, event):
        self.old_pos = None

app = QApplication(sys.argv)

launcher = SpiderLauncher()

def hotkey_callback():

    launcher.show_requested.emit()

keyboard.add_hotkey(
    "alt+shift+r",
    hotkey_callback
)

screen = app.primaryScreen().availableGeometry()

launcher.move(
    (screen.width() - launcher.width()) // 2,
    120
)

launcher.hide()

sys.exit(app.exec())
