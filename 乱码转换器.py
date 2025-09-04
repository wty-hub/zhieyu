import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                            QTextEdit, QComboBox, QPushButton, QLabel, QSplitter, QGroupBox,
                            QRadioButton, QButtonGroup, QTabWidget)
from PyQt5.QtCore import Qt, pyqtSlot, QSize
from PyQt5.QtGui import QFont, QFontDatabase

# 支持的编码列表
SUPPORTED_ENCODINGS = [
    'utf-8', 'utf-16', 'utf-32', 
    'ascii', 'gb2312', 'gbk', 'big5',
    'latin-1', 'shift_jis', 'euc-jp', 'euc-kr',
    'iso-8859-1'
]

class String:
    def __init__(self, origin_string: str, encoding: str):
        if encoding not in SUPPORTED_ENCODINGS:
            raise ValueError(f"不支持的编码: {encoding}")
        try:
            self.bytes = origin_string.encode(encoding, errors='replace')
        except Exception as e:
            self.bytes = b''
            print(f"编码错误: {e}")
        self.encoding = encoding
    
    @classmethod
    def from_bytes(cls, byte_data, encoding):
        """从字节数据创建String实例"""
        obj = cls("", "utf-8")  # 创建一个临时对象
        obj.bytes = byte_data
        obj.encoding = encoding
        return obj
    
    def __str__(self):
        try:
            return self.bytes.decode(self.encoding, errors='replace')
        except Exception as e:
            print(f"解码错误: {e}")
            return "解码失败"
    
    def reinterpret(self, encoding: str):
        """用新编码重新解释字节数据"""
        if encoding not in SUPPORTED_ENCODINGS:
            raise ValueError(f"不支持的编码: {encoding}")
        return String.from_bytes(self.bytes, encoding)


class EncodingConverterTab(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
    
    def initUI(self):
        # 创建布局
        main_layout = QVBoxLayout()
        
        # 源文本区域
        source_group = QGroupBox("源文本")
        source_layout = QVBoxLayout()
        
        # 源文本输入区
        self.source_text = QTextEdit()
        self.source_text.setPlaceholderText("在此处输入文本...")
        self.source_text.setMinimumHeight(150)  # 设置最小高度
        font = QFont("Consolas", 11)  # 使用等宽字体
        self.source_text.setFont(font)
        source_layout.addWidget(self.source_text)
        
        # 源编码选择
        encoding_layout = QHBoxLayout()
        encoding_layout.addWidget(QLabel("源编码:"))
        self.source_encoding = QComboBox()
        self.source_encoding.addItems(SUPPORTED_ENCODINGS)
        self.source_encoding.setCurrentText("utf-8")
        encoding_layout.addWidget(self.source_encoding)
        source_layout.addLayout(encoding_layout)
        
        source_group.setLayout(source_layout)
        main_layout.addWidget(source_group)
        
        # 目标编码选择
        target_encoding_layout = QHBoxLayout()
        target_encoding_layout.addWidget(QLabel("目标编码:"))
        self.target_encoding = QComboBox()
        self.target_encoding.addItems(SUPPORTED_ENCODINGS)
        self.target_encoding.setCurrentText("gbk")
        target_encoding_layout.addWidget(self.target_encoding)
        
        # 转换按钮
        self.convert_btn = QPushButton("转换")
        self.convert_btn.clicked.connect(self.convert_text)
        self.convert_btn.setMinimumHeight(40)  # 增加按钮高度
        self.convert_btn.setStyleSheet("font-weight: bold;")  # 加粗按钮文字
        target_encoding_layout.addWidget(self.convert_btn)
        
        main_layout.addLayout(target_encoding_layout)
        
        # 结果文本区域
        result_group = QGroupBox("转换结果")
        result_layout = QVBoxLayout()
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMinimumHeight(150)  # 设置最小高度
        font = QFont("Consolas", 11)  # 使用等宽字体
        self.result_text.setFont(font)
        result_layout.addWidget(self.result_text)
        result_group.setLayout(result_layout)
        
        main_layout.addWidget(result_group)
        
        # 设置主布局
        self.setLayout(main_layout)
    
    @pyqtSlot()
    def convert_text(self):
        source = self.source_text.toPlainText()
        source_enc = self.source_encoding.currentText()
        target_enc = self.target_encoding.currentText()
        
        if not source:
            self.result_text.setText("请输入源文本")
            return
        
        try:
            # 使用String类进行编码转换
            str_obj = String(source, source_enc)
            result = str_obj.reinterpret(target_enc)
            self.result_text.setText(str(result))
        except Exception as e:
            self.result_text.setText(f"转换失败: {str(e)}")


class ByteViewerTab(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
    
    def initUI(self):
        # 创建布局
        main_layout = QVBoxLayout()
        
        # 输入区域
        input_group = QGroupBox("输入")
        input_layout = QVBoxLayout()
        
        # 输入类型选择
        input_type_layout = QHBoxLayout()
        self.text_radio = QRadioButton("文本输入")
        self.hex_radio = QRadioButton("十六进制输入")
        self.text_radio.setChecked(True)
        
        self.input_type_group = QButtonGroup()
        self.input_type_group.addButton(self.text_radio, 1)
        self.input_type_group.addButton(self.hex_radio, 2)
        self.input_type_group.buttonClicked.connect(self.toggle_input_mode)
        
        input_type_layout.addWidget(self.text_radio)
        input_type_layout.addWidget(self.hex_radio)
        input_layout.addLayout(input_type_layout)
        
        # 输入文本区
        self.input_text = QTextEdit()
        self.input_text.setPlaceholderText("在此处输入文本...")
        self.input_text.setMinimumHeight(120)  # 设置最小高度
        font = QFont("Consolas", 11)  # 使用等宽字体
        self.input_text.setFont(font)
        input_layout.addWidget(self.input_text)
        
        # 输入编码选择（文本模式时显示）
        self.encoding_layout = QHBoxLayout()
        self.encoding_layout.addWidget(QLabel("编码:"))
        self.input_encoding = QComboBox()
        self.input_encoding.addItems(SUPPORTED_ENCODINGS)
        self.input_encoding.setCurrentText("utf-8")
        self.encoding_layout.addWidget(self.input_encoding)
        input_layout.addLayout(self.encoding_layout)
        
        input_group.setLayout(input_layout)
        main_layout.addWidget(input_group)
        
        # 分析按钮
        self.analyze_btn = QPushButton("分析字节")
        self.analyze_btn.setMinimumHeight(40)  # 增加按钮高度
        self.analyze_btn.setStyleSheet("font-weight: bold;")  # 加粗按钮文字
        self.analyze_btn.clicked.connect(self.analyze_bytes)
        main_layout.addWidget(self.analyze_btn)
        
        # 字节查看区
        bytes_group = QGroupBox("字节分析")
        bytes_layout = QVBoxLayout()
        
        # 十六进制查看
        hex_layout = QHBoxLayout()
        hex_layout.addWidget(QLabel("十六进制:"))
        self.hex_view = QTextEdit()
        self.hex_view.setReadOnly(True)
        self.hex_view.setMinimumHeight(100)  # 设置最小高度
        self.hex_view.setFont(QFont("Courier New", 14))  # 增大字体
        hex_layout.addWidget(self.hex_view)
        bytes_layout.addLayout(hex_layout)
        
        # 解码尝试区
        decode_group = QGroupBox("各编码解释结果")
        decode_layout = QVBoxLayout()
        self.decode_results = QTextEdit()
        self.decode_results.setReadOnly(True)
        self.decode_results.setMinimumHeight(150)  # 设置最小高度
        self.decode_results.setFont(QFont("Consolas", 11))  # 使用等宽字体并增大
        decode_layout.addWidget(self.decode_results)
        decode_group.setLayout(decode_layout)
        bytes_layout.addWidget(decode_group)
        
        bytes_group.setLayout(bytes_layout)
        main_layout.addWidget(bytes_group)
        
        self.setLayout(main_layout)
    
    def toggle_input_mode(self, button):
        if button == self.text_radio:
            self.input_text.setPlaceholderText("在此处输入文本...")
            for i in range(self.encoding_layout.count()):
                item = self.encoding_layout.itemAt(i)
                if item:
                    widget = item.widget()
                    if widget:
                        widget.setVisible(True)
        else:  # 十六进制模式
            self.input_text.setPlaceholderText("在此处输入十六进制，格式如: 48 65 6C 6C 6F 或 48656C6C6F")
            for i in range(self.encoding_layout.count()):
                item = self.encoding_layout.itemAt(i)
                if item:
                    widget = item.widget()
                    if widget:
                        widget.setVisible(False)
    
    @pyqtSlot()
    def analyze_bytes(self):
        input_data = self.input_text.toPlainText().strip()
        if not input_data:
            self.hex_view.setText("请输入数据")
            return
        
        try:
            if self.text_radio.isChecked():
                # 文本模式
                encoding = self.input_encoding.currentText()
                byte_data = input_data.encode(encoding, errors='replace')
            else:
                # 十六进制模式
                # 移除所有空格和换行符
                hex_str = ''.join(input_data.split())
                byte_data = bytes.fromhex(hex_str)
            
            # 显示十六进制
            hex_str = ' '.join(f"{b:02X}" for b in byte_data)
            self.hex_view.setText(hex_str)
            
            # 尝试各种编码解释
            results = []
            for enc in SUPPORTED_ENCODINGS:
                try:
                    decoded = byte_data.decode(enc, errors='replace')
                    results.append(f"{enc}: {decoded}")
                except Exception as e:
                    results.append(f"{enc}: 解码失败 - {str(e)}")
            
            self.decode_results.setText('\n'.join(results))
        except Exception as e:
            self.hex_view.setText(f"处理失败: {str(e)}")
            self.decode_results.setText("")


class EncodingConverterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
    
    def initUI(self):
        self.setWindowTitle("乱码转换工具")
        # 设置全局字体
        app_font = QFont()
        QApplication.setFont(app_font)
        
        # 创建选项卡
        self.tabs = QTabWidget()
        
        self.converter_tab = EncodingConverterTab()
        self.byte_viewer_tab = ByteViewerTab()
        
        self.tabs.addTab(self.converter_tab, "编码转换")
        self.tabs.addTab(self.byte_viewer_tab, "字节查看器")
        
        # 设置标签栏高度和字体
        self.setTabBarHeight(30)
        
        self.setCentralWidget(self.tabs)
    
    def setTabBarHeight(self, height):
        # 自定义方法设置标签栏高度和宽度
        style = f"""
            QTabBar::tab {{
                height: {height}px;
                min-width: 120px;
                max-width: 200px;
                font-size: 14px;
                font-weight: bold;
            }}
        """
        self.tabs.setStyleSheet(style)


if __name__ == '__main__':
    
    # 启用高DPI缩放
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    
    # 设置应用程序样式表
    app.setStyleSheet("""
        QGroupBox {
            font-size: 14px;
            font-weight: bold;
            margin-top: 12px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }
        QPushButton {
            min-height: 32px;
            min-width: 120px;
            font-size: 14px;
            padding: 6px;
        }
        QComboBox {
            min-height: 28px;
            min-width: 150px;
            font-size: 13px;
            padding: 4px;
        }
        QTextEdit {
            font-family: "Consolas", "Courier New", monospace;
            font-size: 14px;
            line-height: 1.4;
        }
        QRadioButton {
            font-size: 14px;
            min-height: 28px;
        }
        QLabel {
            font-size: 14px;
        }
    """)

    
    ex = EncodingConverterApp()
    ex.show()
    sys.exit(app.exec_())
