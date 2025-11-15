#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, 
    QFileDialog, QVBoxLayout, QHBoxLayout, QComboBox, QGroupBox,
    QProgressBar, QTextEdit, QLineEdit, QGridLayout, QMessageBox,
    QSplitter, QFrame, QCheckBox
)
from PyQt6.QtGui import QPalette, QColor, QPixmap, QFont
from PyQt6.QtCore import Qt, QThread, pyqtSignal

# 导入segment_tool中的函数
from segment_anything import sam_model_registry
import torch
from segment_tool import auto_everything, prompt_mode
from model_downloader import check_and_download_model


class SegmentationWorker(QThread):
    """工作线程，用于在后台执行分割任务"""
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

    def __init__(self, mode, image_path, model, output_dir, save_regions=True):
        super().__init__()
        self.mode = mode
        self.image_path = image_path
        self.model = model
        self.output_dir = output_dir
        self.save_regions = save_regions

    def run(self):
        try:
            self.progress.emit("开始处理...")
            if self.mode == 'auto':
                auto_everything(self.image_path, self.model, self.output_dir, self.save_regions)
            else:
                prompt_mode(self.image_path, self.model, self.output_dir, self.mode)
            
            # 生成输出文件名
            base_name = os.path.basename(self.image_path).rsplit('.', 1)[0]
            if self.mode == 'auto':
                result_file = os.path.join(self.output_dir, f"{base_name}_auto.png")
            else:
                result_file = os.path.join(self.output_dir, f"{base_name}_{self.mode}.png")
                
            self.finished.emit(result_file)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.model = None
        self.image_path = ""
        self.output_dir = "output"
        self.result_file = ""
        
        # 设置应用样式
        self.setup_style()
        
        # 初始化UI
        self.init_ui()
        
        # 加载模型
        self.load_model()

    def setup_style(self):
        """设置应用样式"""
        # 设置应用程序样式
        app = QApplication.instance()
        if app:
            # 设置深色主题
            palette = QPalette()
            palette.setColor(QPalette.ColorRole.Window, QColor(53, 53, 53))
            palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
            palette.setColor(QPalette.ColorRole.Base, QColor(25, 25, 25))
            palette.setColor(QPalette.ColorRole.AlternateBase, QColor(53, 53, 53))
            palette.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
            palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
            palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
            palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
            palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
            palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
            palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
            palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
            palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)
            app.setPalette(palette)
            
            # 设置样式表
            app.setStyleSheet("""
                QMainWindow {
                    background-color: #2d2d2d;
                }
                
                QGroupBox {
                    font-weight: bold;
                    border: 1px solid #555555;
                    border-radius: 5px;
                    margin-top: 1ex;
                    padding-top: 10px;
                }
                
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 5px 0 5px;
                }
                
                QPushButton {
                    background-color: #3a3a3a;
                    border: 1px solid #555555;
                    border-radius: 4px;
                    padding: 6px;
                    min-width: 80px;
                }
                
                QPushButton:hover {
                    background-color: #4a4a4a;
                }
                
                QPushButton:pressed {
                    background-color: #2a2a2a;
                }
                
                QPushButton:disabled {
                    background-color: #2a2a2a;
                    color: #666666;
                }
                
                QLineEdit {
                    padding: 5px;
                    border: 1px solid #555555;
                    border-radius: 4px;
                    background-color: #3a3a3a;
                }
                
                QComboBox {
                    padding: 5px;
                    border: 1px solid #555555;
                    border-radius: 4px;
                    background-color: #3a3a3a;
                }
                
                QProgressBar {
                    border: 1px solid #555555;
                    border-radius: 4px;
                    text-align: center;
                }
                
                QProgressBar::chunk {
                    background-color: #2e7dde;
                }
                
                QTextEdit {
                    border: 1px solid #555555;
                    border-radius: 4px;
                    background-color: #3a3a3a;
                }
                
                QLabel {
                    color: #ffffff;
                }
                
                QCheckBox {
                    color: #ffffff;
                }
            """)

    def init_ui(self):
        self.setWindowTitle('SAM 图像分割工具')
        self.setGeometry(100, 100, 1200, 800)

        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        
        # 使用分割器来允许调整大小
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # 左侧控制面板
        control_panel = self.create_control_panel()
        splitter.addWidget(control_panel)
        
        # 右侧图像显示区域
        image_display = self.create_image_display()
        splitter.addWidget(image_display)
        
        # 设置初始大小比例
        splitter.setSizes([400, 800])

    def create_control_panel(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        widget.setMinimumWidth(350)
        
        # 标题
        title_label = QLabel("SAM 图像分割工具")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("margin: 10px; color: #2e7dde;")
        layout.addWidget(title_label)
        
        # 输入设置组
        input_group = QGroupBox("输入设置")
        input_layout = QGridLayout()
        
        # 图像选择
        self.image_path_edit = QLineEdit()
        self.image_path_edit.setReadOnly(True)
        select_image_btn = QPushButton("选择图像")
        select_image_btn.clicked.connect(self.select_image)
        input_layout.addWidget(QLabel("图像路径:"), 0, 0)
        input_layout.addWidget(self.image_path_edit, 0, 1)
        input_layout.addWidget(select_image_btn, 0, 2)
        
        # 输出目录
        self.output_dir_edit = QLineEdit()
        self.output_dir_edit.setText(self.output_dir)
        self.output_dir_edit.textChanged.connect(self.update_output_dir)
        select_output_btn = QPushButton("浏览")
        select_output_btn.clicked.connect(self.select_output_dir)
        input_layout.addWidget(QLabel("输出目录:"), 1, 0)
        input_layout.addWidget(self.output_dir_edit, 1, 1)
        input_layout.addWidget(select_output_btn, 1, 2)
        
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        # 分割参数组
        params_group = QGroupBox("分割参数")
        params_layout = QVBoxLayout()
        
        # 模式选择
        mode_layout = QHBoxLayout()
        mode_layout.addWidget(QLabel("分割模式:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(['自动 (auto)', '点提示 (point)', '框提示 (box)'])
        mode_layout.addWidget(self.mode_combo)
        mode_layout.addStretch()
        params_layout.addLayout(mode_layout)
        
        # 保存区域选项（仅在自动模式下可用）
        self.save_regions_checkbox = QCheckBox("保存每个区域的图像")
        self.save_regions_checkbox.setChecked(True)
        params_layout.addWidget(self.save_regions_checkbox)
        
        params_group.setLayout(params_layout)
        layout.addWidget(params_group)
        
        # 控制按钮
        button_layout = QHBoxLayout()
        self.run_btn = QPushButton("开始分割")
        self.run_btn.clicked.connect(self.run_segmentation)
        self.run_btn.setEnabled(False)
        self.run_btn.setStyleSheet("background-color: #2e7dde; font-weight: bold;")
        
        button_layout.addWidget(self.run_btn)
        layout.addLayout(button_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(25)
        layout.addWidget(self.progress_bar)
        
        # 日志输出
        log_label = QLabel("处理日志:")
        layout.addWidget(log_label)
        
        self.log_output = QTextEdit()
        self.log_output.setMaximumHeight(150)
        self.log_output.setReadOnly(True)
        layout.addWidget(self.log_output)
        
        layout.addStretch()
        return widget

    def create_image_display(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 创建一个容器用于图像显示
        image_container = QFrame()
        image_container.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Raised)
        image_container.setStyleSheet("background-color: #1e1e1e; border-radius: 8px;")
        image_layout = QVBoxLayout(image_container)
        
        # 原图像显示
        original_label = QLabel("原图像")
        original_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        original_font = QFont()
        original_font.setBold(True)
        original_label.setFont(original_font)
        self.original_image_label = QLabel()
        self.original_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.original_image_label.setMinimumSize(400, 300)
        self.original_image_label.setStyleSheet("background-color: #2d2d2d; border: 1px solid #555555; border-radius: 4px;")
        
        # 结果图像显示
        result_label = QLabel("分割结果")
        result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        result_font = QFont()
        result_font.setBold(True)
        result_label.setFont(result_font)
        self.result_image_label = QLabel()
        self.result_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_image_label.setMinimumSize(400, 300)
        self.result_image_label.setStyleSheet("background-color: #2d2d2d; border: 1px solid #555555; border-radius: 4px;")
        
        image_layout.addWidget(original_label)
        image_layout.addWidget(self.original_image_label)
        image_layout.addWidget(result_label)
        image_layout.addWidget(self.result_image_label)
        
        layout.addWidget(image_container)
        return widget

    def load_model(self):
        """加载模型"""
        self.log_output.append("正在加载模型...")
        self.progress_bar.setVisible(True)
        self.progress_bar.setFormat("正在加载模型...")
        
        try:
            weights_path = 'weights/sam_vit_b_01ec64.pth'
            check_and_download_model(weights_path)
            
            device = 'cuda' if torch.cuda.is_available() else 'cpu'
            self.model = sam_model_registry['vit_b'](checkpoint=weights_path)
            self.model.to(device=device)
            
            self.log_output.append(f"模型加载完成，使用设备: {device}")
            self.progress_bar.setVisible(False)
        except Exception as e:
            self.log_output.append(f"模型加载失败: {str(e)}")
            self.progress_bar.setVisible(False)
            QMessageBox.critical(self, "错误", f"模型加载失败: {str(e)}")

    def select_image(self):
        """选择图像文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图像", "", "图像文件 (*.png *.jpg *.jpeg *.bmp)"
        )
        
        if file_path:
            self.image_path = file_path
            self.image_path_edit.setText(file_path)
            
            # 显示原图像
            pixmap = QPixmap(file_path)
            self.original_image_label.setPixmap(pixmap.scaled(
                self.original_image_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
            
            # 清除之前的结果显示
            self.result_image_label.clear()
            
            # 启用运行按钮
            self.run_btn.setEnabled(True)
            
            self.log_output.append(f"选择了图像: {file_path}")

    def select_output_dir(self):
        """选择输出目录"""
        directory = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if directory:
            self.output_dir = directory
            self.output_dir_edit.setText(directory)
            self.log_output.append(f"输出目录设置为: {directory}")

    def update_output_dir(self, text):
        """更新输出目录"""
        self.output_dir = text

    def run_segmentation(self):
        """执行分割"""
        if not self.image_path:
            QMessageBox.warning(self, "警告", "请先选择图像文件")
            return
            
        if not self.model:
            QMessageBox.warning(self, "警告", "模型未加载完成，请稍后再试")
            return
            
        # 解析模式
        mode_text = self.mode_combo.currentText()
        if 'auto' in mode_text:
            mode = 'auto'
        elif 'point' in mode_text:
            mode = 'point'
        else:
            mode = 'box'
            
        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 禁用控件
        self.run_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setFormat("正在处理...")
        
        # 获取保存区域选项的状态
        save_regions = self.save_regions_checkbox.isChecked()
        
        # 启动工作线程
        self.worker = SegmentationWorker(mode, self.image_path, self.model, self.output_dir, save_regions)
        self.worker.finished.connect(self.on_segmentation_finished)
        self.worker.error.connect(self.on_segmentation_error)
        self.worker.progress.connect(self.on_progress_update)
        self.worker.start()

    def on_segmentation_finished(self, result_file):
        """分割完成回调"""
        self.result_file = result_file
        self.progress_bar.setVisible(False)
        self.run_btn.setEnabled(True)
        
        self.log_output.append(f"分割完成，结果保存至: {result_file}")
        QMessageBox.information(self, "完成", f"分割已完成\n结果保存至: {result_file}")
        
        # 自动显示结果图像
        self.view_result()

    def on_segmentation_error(self, error_msg):
        """分割出错回调"""
        self.progress_bar.setVisible(False)
        self.run_btn.setEnabled(True)
        
        self.log_output.append(f"分割出错: {error_msg}")
        QMessageBox.critical(self, "错误", f"分割过程中发生错误:\n{error_msg}")

    def on_progress_update(self, message):
        """进度更新回调"""
        self.log_output.append(message)

    def view_result(self):
        """查看结果"""
        if self.result_file and os.path.exists(self.result_file):
            pixmap = QPixmap(self.result_file)
            self.result_image_label.setPixmap(pixmap.scaled(
                self.result_image_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        else:
            QMessageBox.warning(self, "警告", "结果文件不存在")


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()