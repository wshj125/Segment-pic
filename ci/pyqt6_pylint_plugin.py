# ci/pyqt6_pylint_plugin.py
# 让 PyLint 承认 PyQt6 的动态导出名字
def register(linter):
    # 1. 忽略 no-name-in-module
    linter.config.ignored_modules.extend([
        'PyQt6', 'PyQt6.QtCore', 'PyQt6.QtGui', 'PyQt6.QtWidgets',
        'PyQt6.QtNetwork', 'PyQt6.QtOpenGL', 'PyQt6.QtSql', 'PyQt6.QtMultimedia'
    ])

    # 2. 把最常用的类标记为“生成成员”，从而同时消除 no-member 误报
    extra = {
        'QApplication', 'QMainWindow', 'QWidget', 'QPushButton', 'QLabel',
        'QLineEdit', 'QTextEdit', 'QCheckBox', 'QRadioButton', 'QComboBox',
        'QSpinBox', 'QDoubleSpinBox', 'QSlider', 'QProgressBar', 'QTabWidget',
        'QGroupBox', 'QFrame', 'QDialog', 'QMessageBox', 'QFileDialog',
        'QColorDialog', 'QFontDialog', 'QInputDialog', 'QMenuBar', 'QToolBar',
        'QStatusBar', 'QSystemTrayIcon', 'QTimer', 'QThread', 'pyqtSignal',
        'pyqtSlot', 'Qt', 'QEvent', 'QMouseEvent', 'QKeyEvent', 'QPaintEvent',
        'QResizeEvent', 'QCloseEvent', 'QShowEvent', 'QHideEvent', 'QMoveEvent',
        'QFocusEvent', 'QWheelEvent', 'QContextMenuEvent', 'QPixmap', 'QImage',
        'QIcon', 'QFont', 'QColor', 'QPalette', 'QBrush', 'QPen', 'QPainter',
        'QRect', 'QRectF', 'QSize', 'QSizeF', 'QPoint', 'QPointF', 'QLine',
        'QLineF', 'QTransform', 'QMatrix', 'QRegion', 'QPolygon', 'QPolygonF',
    }
    linter.config.generated_members.update(extra)
