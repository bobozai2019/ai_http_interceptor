#!/usr/bin/env python3
"""
LLM Interceptor GUI
用于显示拦截器捕获的请求和响应信息
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QTextEdit, QSplitter, QLabel, QTabWidget,
    QListWidgetItem, QMessageBox, QFileDialog, QInputDialog, QShortcut,
    QDialog, QLineEdit, QPushButton, QFrame
)
from PyQt5.QtCore import Qt, QTimer, QFileSystemWatcher, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QTextCursor, QTextCharFormat, QKeySequence, QMouseEvent


class ConsoleWidget(QWidget):
    """Python 命令控制台组件 - 支持持久执行环境"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_viewer = parent
        self.init_ui()
        self.command_history = []
        self.history_index = -1
        
        # 创建持久执行环境
        self.exec_globals = {
            '__builtins__': __builtins__,
            'viewer': self.parent_viewer,
            'self': self.parent_viewer,
            'json': json,
            'sys': sys,
            'os': __import__('os'),
            'Path': Path,
            'datetime': datetime,
            'QFileSystemWatcher': QFileSystemWatcher,
        }
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        
        # 控制台标题
        title_layout = QHBoxLayout()
        title_label = QLabel('Python 控制台')
        title_label.setStyleSheet('font-weight: bold; font-size: 12px; color: #2196F3;')
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        # 清除按钮
        clear_btn = QPushButton('清除')
        clear_btn.setFixedWidth(50)
        clear_btn.setStyleSheet('padding: 2px 5px; font-size: 10px;')
        clear_btn.clicked.connect(self.clear_console)
        title_layout.addWidget(clear_btn)
        
        layout.addLayout(title_layout)
        
        # 输出区域
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setFont(QFont('Consolas', 9))
        self.output_text.setStyleSheet('''
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #333;
                padding: 5px;
            }
        ''')
        self.output_text.setMaximumHeight(150)
        self.output_text.setPlaceholderText('控制台输出...')
        layout.addWidget(self.output_text)
        
        # 输入区域
        input_layout = QHBoxLayout()
        
        prompt_label = QLabel('>>>')
        prompt_label.setStyleSheet('color: #4CAF50; font-weight: bold; font-family: Consolas;')
        input_layout.addWidget(prompt_label)
        
        self.input_line = QLineEdit()
        self.input_line.setFont(QFont('Consolas', 10))
        self.input_line.setStyleSheet('''
            QLineEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #333;
                padding: 5px;
                font-family: Consolas;
            }
        ''')
        self.input_line.returnPressed.connect(self.execute_command)
        self.input_line.installEventFilter(self)
        input_layout.addWidget(self.input_line)
        
        # 执行按钮
        exec_btn = QPushButton('执行')
        exec_btn.setFixedWidth(60)
        exec_btn.clicked.connect(self.execute_command)
        input_layout.addWidget(exec_btn)
        
        layout.addLayout(input_layout)
        
        # 添加欢迎信息
        self.append_output("Python 控制台已启动", color="#4CAF50")
        self.append_output("可用变量: viewer (主窗口实例)", color="#2196F3")
        self.append_output("提示: 按上下键浏览历史命令", color="#888888")
        self.append_output("特性: 支持持久环境，import 的模块会一直保留", color="#FF9800")
        self.append_output("-" * 50, color="#666666")
        
    def eventFilter(self, obj, event):
        """处理键盘事件（上下键浏览历史）"""
        if obj == self.input_line and event.type() == event.KeyPress:
            if event.key() == Qt.Key_Up:
                self.show_previous_command()
                return True
            elif event.key() == Qt.Key_Down:
                self.show_next_command()
                return True
        return super().eventFilter(obj, event)
        
    def show_previous_command(self):
        """显示上一条历史命令"""
        if self.command_history and self.history_index > 0:
            self.history_index -= 1
            self.input_line.setText(self.command_history[self.history_index])
        elif self.command_history and self.history_index == -1:
            self.history_index = len(self.command_history) - 1
            self.input_line.setText(self.command_history[self.history_index])
            
    def show_next_command(self):
        """显示下一条历史命令"""
        if self.command_history and self.history_index < len(self.command_history) - 1:
            self.history_index += 1
            self.input_line.setText(self.command_history[self.history_index])
        elif self.history_index == len(self.command_history) - 1:
            self.history_index = -1
            self.input_line.clear()
            
    def clear_console(self):
        """清除控制台输出"""
        self.output_text.clear()
        self.append_output("控制台已清除", color="#4CAF50")
        
    def append_output(self, text, color="#d4d4d4"):
        """添加输出到控制台"""
        cursor = self.output_text.textCursor()
        cursor.movePosition(QTextCursor.End)
        
        # 设置文本颜色
        format = QTextCharFormat()
        format.setForeground(QColor(color))
        cursor.setCharFormat(format)
        
        cursor.insertText(text + '\n')
        self.output_text.setTextCursor(cursor)
        self.output_text.ensureCursorVisible()
        
    def execute_command(self):
        """执行 Python 命令 - 使用持久执行环境"""
        command = self.input_line.text().strip()
        if not command:
            return

        # 添加到历史
        if not self.command_history or self.command_history[-1] != command:
            self.command_history.append(command)
        self.history_index = -1

        # 显示输入的命令
        self.append_output(f">>> {command}", color="#4CAF50")

        # 清空输入框
        self.input_line.clear()

        # 执行命令 - 使用持久执行环境
        try:
            # 尝试作为表达式求值
            try:
                result = eval(command, self.exec_globals)
                if result is not None:
                    self.append_output(repr(result), color="#d4d4d4")
            except SyntaxError:
                # 不是表达式，作为语句执行
                exec(command, self.exec_globals)
                self.append_output("(执行完成)", color="#888888")

        except Exception as e:
            self.append_output(f"错误: {type(e).__name__}: {str(e)}", color="#F44336")
            import traceback
            self.append_output(traceback.format_exc(), color="#F44336")


class SearchDialog(QDialog):
    def __init__(self, parent=None, text_edit=None):
        super().__init__(parent)
        self.text_edit = text_edit
        self.setWindowTitle('搜索')
        self.setFixedSize(400, 150)
        
        layout = QVBoxLayout(self)
        
        input_layout = QHBoxLayout()
        input_label = QLabel('搜索内容:')
        input_layout.addWidget(input_label)
        
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self.on_text_changed)
        input_layout.addWidget(self.search_input)
        
        layout.addLayout(input_layout)
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.next_btn = QPushButton('下一个')
        self.next_btn.setEnabled(False)
        self.next_btn.clicked.connect(self.find_next)
        button_layout.addWidget(self.next_btn)
        
        close_btn = QPushButton('关闭')
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        self.last_find_cursor = None
        self.last_highlight_cursor = None
    
    def clear_highlights(self):
        """清除所有高亮"""
        if not self.text_edit:
            return
        self.text_edit.setExtraSelections([])
    
    def clear_last_highlight(self):
        """清除上一个高亮"""
        if self.last_highlight_cursor and not self.last_highlight_cursor.isNull():
            self.text_edit.setExtraSelections([])
            self.last_highlight_cursor = None
    
    def closeEvent(self, event):
        """关闭对话框时清除所有高亮"""
        self.clear_highlights()
        super().closeEvent(event)
    
    def on_text_changed(self, text):
        if text:
            self.next_btn.setEnabled(True)
            self.find_first()
        else:
            self.next_btn.setEnabled(False)
    
    def find_first(self):
        text = self.search_input.text()
        if not text or not self.text_edit:
            return
        
        document = self.text_edit.document()
        cursor = QTextCursor(document)
        cursor.movePosition(QTextCursor.MoveOperation.Start)
        
        find_cursor = document.find(text, cursor, document.FindFlags())
        if not find_cursor.isNull():
            # 清除所有高亮，只保留当前匹配项
            extra_selections = []
            selection = QTextEdit.ExtraSelection()
            selection.cursor = find_cursor
            # 使用更明确的样式设置
            selection.format.setBackground(QColor('black'))
            selection.format.setForeground(QColor('white'))
            selection.format.setFontWeight(QFont.Bold)
            extra_selections.append(selection)
            self.text_edit.setExtraSelections(extra_selections)
            self.text_edit.setTextCursor(find_cursor)
            self.text_edit.setFocus()
            self.last_find_cursor = find_cursor
            self.last_highlight_cursor = find_cursor
        else:
            # 没有找到匹配项，清除所有高亮
            self.text_edit.setExtraSelections([])
            self.last_find_cursor = None
            self.last_highlight_cursor = None
    
    def find_next(self):
        text = self.search_input.text()
        if not text or not self.text_edit:
            return
        
        document = self.text_edit.document()
        cursor = self.text_edit.textCursor()
        
        find_cursor = document.find(text, cursor, document.FindFlags())
        if not find_cursor.isNull():
            # 清除所有高亮，只保留当前匹配项
            extra_selections = []
            selection = QTextEdit.ExtraSelection()
            selection.cursor = find_cursor
            # 使用更明确的样式设置
            selection.format.setBackground(QColor('black'))
            selection.format.setForeground(QColor('white'))
            selection.format.setFontWeight(QFont.Bold)
            extra_selections.append(selection)
            self.text_edit.setExtraSelections(extra_selections)
            self.text_edit.setTextCursor(find_cursor)
            self.text_edit.setFocus()
            self.last_find_cursor = find_cursor
            self.last_highlight_cursor = find_cursor
        else:
            # 搜索到末尾，从开头重新搜索
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            find_cursor = document.find(text, cursor, document.FindFlags())
            if not find_cursor.isNull():
                # 清除所有高亮，只保留当前匹配项
                extra_selections = []
                selection = QTextEdit.ExtraSelection()
                selection.cursor = find_cursor
                selection.format.setBackground(QColor('#000000'))
                selection.format.setForeground(QColor('#FFFFFF'))
                extra_selections.append(selection)
                self.text_edit.setExtraSelections(extra_selections)
                self.text_edit.setTextCursor(find_cursor)
                self.text_edit.setFocus()
                self.last_find_cursor = find_cursor
                self.last_highlight_cursor = find_cursor
            else:
                # 没有找到匹配项，清除所有高亮
                self.text_edit.setExtraSelections([])
                self.last_find_cursor = None
                self.last_highlight_cursor = None


class TrafficViewer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.log_data = []
        self.current_log_file = None
        self.file_watcher = QFileSystemWatcher()
        self.selected_index = -1
        self.last_data_count = 0
        self.current_request_text = ""
        self.current_response_text = ""
        self.request_scroll_value = 0
        self.response_scroll_value = 0
        self.setup_logging()
        self.init_ui()
        self.load_latest_log()
        # 注意：setup_file_watcher 在 load_latest_log -> load_log_data 中已调用
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('gui_viewer.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info('GUI查看器启动')
        
    def log_info(self, message):
        self.logger.info(message)
        
    def log_error(self, message):
        self.logger.error(message)
        
    def init_ui(self):
        self.setWindowTitle('LLM Interceptor - 流量查看器')
        self.setGeometry(100, 100, 1400, 900)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 安装应用程序级别的事件过滤器，捕获所有鼠标移动
        QApplication.instance().installEventFilter(self)
        
        main_layout = QVBoxLayout(central_widget)
        
        top_bar = QHBoxLayout()
        
        self.file_label = QLabel('日志文件: 未加载')
        self.file_label.setStyleSheet('color: #666; font-size: 12px;')
        top_bar.addWidget(self.file_label)
        
        top_bar.addStretch()
        
        self.count_label = QLabel('记录数: 0')
        self.count_label.setStyleSheet('color: #666; font-size: 12px;')
        top_bar.addWidget(self.count_label)
        
        top_bar.addStretch()
        
        # 坐标显示标签
        self.coord_label = QLabel('坐标: (x: 0, y: 0)')
        self.coord_label.setStyleSheet('color: #2196F3; font-size: 12px; font-weight: bold; padding: 0 10px;')
        top_bar.addWidget(self.coord_label)
        
        # 启用鼠标跟踪
        self.setMouseTracking(True)
        central_widget.setMouseTracking(True)
        
        from PyQt5.QtWidgets import QPushButton
        refresh_btn = QPushButton('刷新')
        refresh_btn.clicked.connect(self.refresh_data)
        top_bar.addWidget(refresh_btn)
        
        search_btn = QPushButton('搜索 (Ctrl+F)')
        search_btn.clicked.connect(self.search_text)
        top_bar.addWidget(search_btn)
        
        open_btn = QPushButton('打开日志文件')
        open_btn.clicked.connect(self.open_log_file)
        top_bar.addWidget(open_btn)
        
        main_layout.addLayout(top_bar)
        
        splitter = QSplitter(Qt.Horizontal)
        
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        left_label = QLabel('请求列表')
        left_label.setStyleSheet('font-weight: bold; font-size: 14px; padding: 5px;')
        left_layout.addWidget(left_label)
        
        self.request_list = QListWidget()
        self.request_list.setStyleSheet('''
            QListWidget {
                border: 1px solid #ddd;
                background-color: #fafafa;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #eee;
            }
            QListWidget::item:selected {
                background-color: #e3f2fd;
                color: #000;
            }
            QListWidget::item:hover {
                background-color: #f5f5f5;
            }
        ''')
        self.request_list.currentRowChanged.connect(self.show_details)
        left_layout.addWidget(self.request_list)
        
        splitter.addWidget(left_panel)
        
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        right_label = QLabel('详细信息')
        right_label.setStyleSheet('font-weight: bold; font-size: 14px; padding: 5px;')
        right_layout.addWidget(right_label)
        
        self.detail_tabs = QTabWidget()
        self.detail_tabs.setStyleSheet('''
            QTabWidget::pane {
                border: 1px solid #ddd;
                background-color: white;
            }
            QTabBar::tab {
                padding: 8px 16px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 2px solid #2196F3;
            }
        ''')
        
        self.request_detail = QTextEdit()
        self.request_detail.setReadOnly(True)
        self.request_detail.setFont(QFont('Consolas', 10))
        self.request_detail.setStyleSheet('''
            QTextEdit {
                background-color: #ffffff;
                border: 2px solid #2196F3;
                padding: 10px;
                border-radius: 4px;
            }
            QScrollBar:vertical {
                width: 14px;
                background: #f0f0f0;
                margin: 0px;
                border-radius: 7px;
            }
            QScrollBar::handle:vertical {
                background: #2196F3;
                min-height: 30px;
                border-radius: 6px;
                margin: 2px;
            }
            QScrollBar::handle:vertical:hover {
                background: #1976D2;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: none;
            }
        ''')
        self.detail_tabs.addTab(self.request_detail, 'Request')
        
        self.response_detail = QTextEdit()
        self.response_detail.setReadOnly(True)
        self.response_detail.setFont(QFont('Consolas', 10))
        self.response_detail.setStyleSheet('''
            QTextEdit {
                background-color: #ffffff;
                border: 2px solid #2196F3;
                padding: 10px;
                border-radius: 4px;
            }
            QScrollBar:vertical {
                width: 14px;
                background: #f0f0f0;
                margin: 0px;
                border-radius: 7px;
            }
            QScrollBar::handle:vertical {
                background: #2196F3;
                min-height: 30px;
                border-radius: 6px;
                margin: 2px;
            }
            QScrollBar::handle:vertical:hover {
                background: #1976D2;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: none;
            }
        ''')
        self.detail_tabs.addTab(self.response_detail, 'Response')
        
        right_layout.addWidget(self.detail_tabs)
        
        splitter.addWidget(right_panel)
        
        splitter.setSizes([400, 1000])
        
        main_layout.addWidget(splitter)
        
        # 添加 Python 控制台
        self.console = ConsoleWidget(self)
        main_layout.addWidget(self.console)
        
        self.auto_refresh_timer = QTimer()
        self.auto_refresh_timer.timeout.connect(self.refresh_data)
        self.auto_refresh_timer.start(5000)
        
        search_shortcut = QShortcut(QKeySequence('Ctrl+F'), self)
        search_shortcut.activated.connect(self.search_text)
        
    def load_latest_log(self):
        log_dir = Path('gui_log')
        if not log_dir.exists():
            log_dir.mkdir(parents=True)
            self.log_info('gui_log目录不存在，已创建')

        # 优先加载固定文件名 llm_traffic_latest.jsonl
        latest_file = log_dir / 'llm_traffic_latest.jsonl'
        if latest_file.exists():
            self.current_log_file = latest_file
            self.file_label.setText(f'日志文件: {self.current_log_file.name}')
            self.log_info(f'加载日志文件: {self.current_log_file.name}')
            self.load_log_data()
            self.setup_file_watcher()
            return

        # 如果固定文件不存在，则查找其他日志文件
        log_files = list(log_dir.glob('llm_traffic_*.jsonl'))
        if not log_files:
            self.file_label.setText('日志文件: 无日志文件')
            self.log_info('gui_log目录下无日志文件')
            return

        self.current_log_file = max(log_files, key=lambda x: x.stat().st_mtime)
        self.file_label.setText(f'日志文件: {self.current_log_file.name}')
        self.log_info(f'加载日志文件: {self.current_log_file.name}')
        self.load_log_data()
        self.setup_file_watcher()
        
    def setup_file_watcher(self):
        if self.current_log_file:
            # 监控日志文件本身和所在目录
            log_dir = str(self.current_log_file.parent)
            log_file = str(self.current_log_file)
            
            # 先移除之前的监控
            self.file_watcher.removePaths(self.file_watcher.files())
            self.file_watcher.removePaths(self.file_watcher.directories())
            
            # 添加新的监控
            if self.file_watcher.addPath(log_file):
                self.log_info(f'开始监控日志文件: {log_file}')
            else:
                self.log_error(f'无法监控日志文件: {log_file}')
                
            if self.file_watcher.addPath(log_dir):
                self.log_info(f'开始监控日志目录: {log_dir}')
            else:
                self.log_error(f'无法监控日志目录: {log_dir}')
                
            self.file_watcher.fileChanged.connect(self.on_file_changed)
            self.file_watcher.directoryChanged.connect(self.on_dir_changed)
            
    def on_file_changed(self, path):
        self.log_info(f'检测到文件变化: {path}')
        if Path(path).name == self.current_log_file.name:
            self.log_info(f'当前日志文件已变化，重新加载')
            self.load_log_data(update_ui=False)
        else:
            self.log_info(f'其他文件变化，忽略: {path}')
            
    def on_dir_changed(self, path):
        self.log_info(f'检测到目录变化: {path}')
        # 检查是否有新的日志文件
        log_dir = Path('gui_log')
        if log_dir.exists():
            log_files = list(log_dir.glob('llm_traffic_*.jsonl'))
            if log_files:
                latest_file = max(log_files, key=lambda x: x.stat().st_mtime)
                if latest_file != self.current_log_file:
                    self.log_info(f'发现新的日志文件: {latest_file.name}')
                    self.current_log_file = latest_file
                    self.file_label.setText(f'日志文件: {self.current_log_file.name}')
                    self.load_log_data()
        
    def open_log_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, '选择日志文件', 'gui_log', 'JSONL Files (*.jsonl)'
        )
        if file_path:
            self.current_log_file = Path(file_path)
            self.file_label.setText(f'日志文件: {self.current_log_file.name}')
            self.log_info(f'打开日志文件: {self.current_log_file.name}')
            self.load_log_data()
            self.setup_file_watcher()
            
    def load_log_data(self, update_ui=True):
        if not self.current_log_file or not self.current_log_file.exists():
            self.log_error('日志文件不存在或路径无效')
            return
            
        self.log_data = []
        try:
            self.log_info(f'开始加载日志文件: {self.current_log_file.name}')
            with open(self.current_log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            data = json.loads(line)
                            self.log_data.append(data)
                        except json.JSONDecodeError as e:
                            self.log_error(f'JSON解析错误: {e}')
                            continue
                            
            self.count_label.setText(f'记录数: {len(self.log_data)}')
            self.log_info(f'成功加载 {len(self.log_data)} 条记录')
            
            if update_ui:
                self.update_list()
            else:
                self.append_new_items()
            
        except FileNotFoundError as e:
            self.log_error(f'文件未找到: {e}')
            QMessageBox.critical(self, '错误', f'日志文件未找到: {e}')
        except PermissionError as e:
            self.log_error(f'权限错误: {e}')
            QMessageBox.critical(self, '错误', f'没有权限读取日志文件: {e}')
        except Exception as e:
            self.log_error(f'加载日志文件失败: {e}')
            QMessageBox.critical(self, '错误', f'加载日志文件失败: {e}')
            
    def refresh_data(self):
        self.log_info('手动刷新数据...')
        if self.current_log_file:
            self.load_log_data(update_ui=False)
        else:
            self.log_info('没有当前日志文件，尝试加载最新日志')
            self.load_latest_log()
            
    def append_new_items(self):
        new_count = len(self.log_data)
        self.log_info(f'append_new_items: 当前记录数={new_count}, 上次记录数={self.last_data_count}')
        
        if new_count <= self.last_data_count:
            self.log_info('没有新记录需要添加')
            return
        
        new_items_count = new_count - self.last_data_count
        self.log_info(f'需要添加 {new_items_count} 条新记录')
        
        should_preserve_details = self.selected_index >= 0 and self.selected_index < len(self.log_data)
        
        for i in range(self.last_data_count, new_count):
            data = self.log_data[i]
            timestamp = data.get('timestamp', 'N/A')
            method = data.get('method', 'N/A')
            url = data.get('url', 'N/A')
            status_code = data.get('status_code', 'N/A')
            
            if timestamp != 'N/A':
                try:
                    dt = datetime.fromisoformat(timestamp)
                    time_str = dt.strftime('%H:%M:%S')
                except:
                    time_str = timestamp[:8] if len(timestamp) >= 8 else timestamp
            else:
                time_str = 'N/A'
                
            url_short = url.split('?')[0].split('/')[-1] if url != 'N/A' else 'N/A'
            if len(url_short) > 30:
                url_short = url_short[:30] + '...'
                
            item_text = f"[{time_str}] {method} {url_short} - {status_code}"
            
            item = QListWidgetItem(item_text)
            
            if status_code != 'N/A':
                if status_code == 200:
                    item.setForeground(QColor('#4CAF50'))
                elif status_code >= 400:
                    item.setForeground(QColor('#F44336'))
                else:
                    item.setForeground(QColor('#FF9800'))
                    
            item.setData(Qt.UserRole, i)
            self.request_list.addItem(item)
        
        self.last_data_count = new_count
        
        if should_preserve_details:
            if self.selected_index >= 0 and self.selected_index < len(self.log_data):
                self.request_list.setCurrentRow(self.selected_index)
                if self.current_request_text:
                    self.request_detail.setPlainText(self.current_request_text)
                    self.request_detail.verticalScrollBar().setValue(self.request_scroll_value)
                if self.current_response_text:
                    self.response_detail.setPlainText(self.current_response_text)
                    self.response_detail.verticalScrollBar().setValue(self.response_scroll_value)
            
    def update_list(self):
        self.request_list.clear()
        
        for i, data in enumerate(self.log_data):
            timestamp = data.get('timestamp', 'N/A')
            method = data.get('method', 'N/A')
            url = data.get('url', 'N/A')
            status_code = data.get('status_code', 'N/A')
            
            if timestamp != 'N/A':
                try:
                    dt = datetime.fromisoformat(timestamp)
                    time_str = dt.strftime('%H:%M:%S')
                except:
                    time_str = timestamp[:8] if len(timestamp) >= 8 else timestamp
            else:
                time_str = 'N/A'
                
            url_short = url.split('?')[0].split('/')[-1] if url != 'N/A' else 'N/A'
            if len(url_short) > 30:
                url_short = url_short[:30] + '...'
                
            item_text = f"[{time_str}] {method} {url_short} - {status_code}"
            
            item = QListWidgetItem(item_text)
            
            if status_code != 'N/A':
                if status_code == 200:
                    item.setForeground(QColor('#4CAF50'))
                elif status_code >= 400:
                    item.setForeground(QColor('#F44336'))
                else:
                    item.setForeground(QColor('#FF9800'))
                    
            item.setData(Qt.UserRole, i)
            self.request_list.addItem(item)
        
        if self.selected_index >= 0 and self.selected_index < len(self.log_data):
            self.request_list.setCurrentRow(self.selected_index)
        
        self.last_data_count = len(self.log_data)
            
    def show_details(self, current_row):
        self.selected_index = current_row
        if current_row < 0 or current_row >= len(self.log_data):
            self.request_detail.clear()
            self.response_detail.clear()
            self.current_request_text = ""
            self.current_response_text = ""
            self.request_scroll_value = 0
            self.response_scroll_value = 0
            return
            
        data = self.log_data[current_row]
        
        request_text = self.format_request(data)
        self.request_detail.setPlainText(request_text)
        self.current_request_text = request_text
        self.request_scroll_value = self.request_detail.verticalScrollBar().value()
        
        response_text = self.format_response(data)
        self.response_detail.setPlainText(response_text)
        self.current_response_text = response_text
        self.response_scroll_value = self.response_detail.verticalScrollBar().value()
    
    def search_text(self):
        """搜索当前详情文本中的指定字符串"""
        if self.selected_index < 0 or self.selected_index >= len(self.log_data):
            QMessageBox.warning(self, '提示', '请先选择一个请求')
            return
        
        current_tab = self.detail_tabs.currentIndex()
        if current_tab == 0:
            text_edit = self.request_detail
        else:
            text_edit = self.response_detail
        
        dialog = SearchDialog(self, text_edit)
        dialog.exec_()
    
    def format_request(self, data):
        lines = []
        
        lines.append("=" * 80)
        lines.append("REQUEST")
        lines.append("=" * 80)
        lines.append("")
        
        lines.append(f"URL: {data.get('url', 'N/A')}")
        lines.append(f"Method: {data.get('method', 'N/A')}")
        lines.append(f"Timestamp: {data.get('timestamp', 'N/A')}")
        lines.append("")
        
        lines.append("-" * 80)
        lines.append("HEADERS")
        lines.append("-" * 80)
        headers = data.get('request_headers', {})
        if headers:
            for key, value in headers.items():
                lines.append(f"{key}: {value}")
        else:
            lines.append("No headers")
        lines.append("")
        
        lines.append("-" * 80)
        lines.append("BODY")
        lines.append("-" * 80)
        body = data.get('request_body', {})
        if body:
            try:
                lines.append(json.dumps(body, indent=2, ensure_ascii=False))
            except:
                lines.append(str(body))
        else:
            lines.append("No body")
        lines.append("")
        
        lines.append("-" * 80)
        lines.append("EXTENSIONS")
        lines.append("-" * 80)
        body = data.get('request_body', {})
        if isinstance(body, dict):
            extensions = body.get('extensions', {})
            if extensions:
                try:
                    lines.append(json.dumps(extensions, indent=2, ensure_ascii=False))
                except:
                    lines.append(str(extensions))
            else:
                lines.append("No extensions")
        else:
            lines.append("No extensions")
            
        return '\n'.join(lines)
        
    def format_response(self, data):
        lines = []
        
        lines.append("=" * 80)
        lines.append("RESPONSE")
        lines.append("=" * 80)
        lines.append("")
        
        lines.append(f"Status Code: {data.get('status_code', 'N/A')}")
        lines.append(f"Is Streaming: {data.get('is_streaming', 'N/A')}")
        lines.append("")
        
        lines.append("-" * 80)
        lines.append("HEADERS")
        lines.append("-" * 80)
        headers = data.get('response_headers', {})
        if headers:
            for key, value in headers.items():
                lines.append(f"{key}: {value}")
        else:
            lines.append("No headers")
        lines.append("")
        
        lines.append("-" * 80)
        lines.append("CONTENT")
        lines.append("-" * 80)
        body = data.get('response_body', {})
        if body:
            if isinstance(body, dict):
                for key, value in body.items():
                    lines.append(f"\n[{key}]")
                    if isinstance(value, dict):
                        try:
                            lines.append(json.dumps(value, indent=2, ensure_ascii=False))
                        except:
                            lines.append(str(value))
                    elif isinstance(value, list):
                        for idx, item in enumerate(value):
                            lines.append(f"\n  [{idx}]")
                            if isinstance(item, dict):
                                try:
                                    lines.append(json.dumps(item, indent=4, ensure_ascii=False))
                                except:
                                    lines.append(str(item))
                            else:
                                lines.append(f"    {item}")
                    else:
                        lines.append(str(value))
            elif isinstance(body, list):
                for idx, item in enumerate(body):
                    lines.append(f"\n[{idx}]")
                    if isinstance(item, dict):
                        try:
                            lines.append(json.dumps(item, indent=2, ensure_ascii=False))
                        except:
                            lines.append(str(item))
                    else:
                        lines.append(str(item))
            else:
                lines.append(str(body))
        else:
            lines.append("No content")
            
        return '\n'.join(lines)
    
    def eventFilter(self, obj, event):
        """全局事件过滤器，捕获所有鼠标移动事件"""
        if event.type() == event.MouseMove:
            # 获取鼠标在屏幕上的全局坐标
            global_pos = event.globalPos()
            # 转换为主窗口的相对坐标
            local_pos = self.mapFromGlobal(global_pos)
            x, y = local_pos.x(), local_pos.y()
            
            # 检查鼠标是否在主窗口内
            if self.rect().contains(local_pos):
                self.coord_label.setText(f'坐标: (x: {x}, y: {y})')
        
        return super().eventFilter(obj, event)
    
    def mousePressEvent(self, event: QMouseEvent):
        """处理鼠标点击事件，显示相对于主窗口的坐标"""
        pos = event.pos()
        x, y = pos.x(), pos.y()
        
        self.coord_label.setText(f'坐标: (x: {x}, y: {y})')
        print(f"[点击坐标] 相对于主窗口: (x: {x}, y: {y})")
        self.log_info(f"鼠标点击坐标: ({x}, {y})")
        
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event: QMouseEvent):
        """处理鼠标移动事件，实时显示坐标"""
        pos = event.pos()
        x, y = pos.x(), pos.y()
        
        self.coord_label.setText(f'坐标: (x: {x}, y: {y})')
        
        super().mouseMoveEvent(event)


def main():
    app = QApplication(sys.argv)
    
    app.setStyle('Fusion')
    
    app.setStyleSheet('''
        QMainWindow {
            background-color: #f5f5f5;
        }
        QLabel {
            color: #333;
        }
        QPushButton {
            padding: 6px 12px;
            background-color: #2196F3;
            color: white;
            border: none;
            border-radius: 3px;
        }
        QPushButton:hover {
            background-color: #1976D2;
        }
        QPushButton:pressed {
            background-color: #0D47A1;
        }
    ''')
    
    viewer = TrafficViewer()
    viewer.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()