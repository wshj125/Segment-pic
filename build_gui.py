# -*- coding: utf-8 -*-

"""
PyInstaller 打包脚本
用于将 SAM 图像分割工具打包为独立的可执行文件
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python():
    """检查 Python 是否可用"""
    try:
        result = subprocess.run([sys.executable, "--version"], 
                              capture_output=True, text=True, timeout=10)
        print(f"找到 Python: {result.stdout.strip()}")
        return True
    except Exception as e:
        print(f"找不到 Python: {e}")
        return False

def install_pyinstaller():
    """确保 PyInstaller 已安装"""
    try:
        import PyInstaller
        print("PyInstaller 已安装")
        return True
    except ImportError:
        print("正在安装 PyInstaller...")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", 
                "install", "pyinstaller"
            ])
            print("PyInstaller 安装成功")
            return True
        except subprocess.CalledProcessError as e:
            print(f"PyInstaller 安装失败: {e}")
            return False

def create_spec_file():
    """创建 spec 文件用于 PyInstaller 打包"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['gui_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('weights/*', 'weights'),
        ('README.md', '.'),
    ],
    hiddenimports=[
        'cv2',
        'numpy',
        'matplotlib',
        'matplotlib.backends.backend_qt5agg',
        'PyQt6.sip',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'segment_anything',
        'segment_anything.modeling',
        'segment_anything.utils',
        'segment_anything.utils.amg',
        'segment_anything.utils.transforms',
        'segment_anything.utils.onnx',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SAM图像分割工具',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None
)
'''
    
    with open('gui_app.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    print("已创建 gui_app.spec 文件")

def build_executable():
    """使用 PyInstaller 构建可执行文件"""
    print("开始构建可执行文件...")
    
    # 检查 spec 文件是否存在
    if not os.path.exists('gui_app.spec'):
        create_spec_file()
    
    # 运行 PyInstaller
    try:
        subprocess.check_call([
            sys.executable, '-m', 'PyInstaller', 
            '--clean',
            'gui_app.spec'
        ])
        print("构建完成!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"构建失败: {e}")
        return False
    except FileNotFoundError:
        print("找不到 PyInstaller，请确保已正确安装")
        return False

def copy_required_files():
    """复制必要的文件到 dist 目录"""
    dist_dir = 'dist'
    if not os.path.exists(dist_dir):
        os.makedirs(dist_dir)
    
    # 复制 README 文件
    if os.path.exists('README.md'):
        shutil.copy('README.md', os.path.join(dist_dir, 'README.md'))
    
    # 创建空的 weights 目录（如果不存在）
    weights_dir = os.path.join(dist_dir, 'weights')
    if not os.path.exists(weights_dir):
        os.makedirs(weights_dir)
    
    print("已复制必要文件到 dist 目录")

def main():
    """主函数"""
    print("SAM 图像分割工具打包脚本")
    print("=" * 40)
    
    # 确保在正确的目录中
    script_dir = Path(__file__).parent.resolve()
    os.chdir(script_dir)
    print(f"工作目录: {os.getcwd()}")
    
    # 检查 Python
    if not check_python():
        print("错误: 未找到可用的 Python 环境")
        sys.exit(1)
    
    # 安装 PyInstaller
    if not install_pyinstaller():
        print("错误: PyInstaller 安装失败")
        sys.exit(1)
    
    # 创建 spec 文件
    create_spec_file()
    
    # 构建可执行文件
    if build_executable():
        # 复制必要文件
        copy_required_files()
        print("\\n打包成功!")
        print("可执行文件位于 dist/ 目录中")
    else:
        print("\\n打包失败!")
        sys.exit(1)

if __name__ == '__main__':
    main()