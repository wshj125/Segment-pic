# Segment Anything 图像分割工具

这是一个基于 Segment Anything Model (SAM) 和 PyTorch 构建的离线图像分割工具。

## 功能特点

- 离线运行，无需网络连接即可进行图像分割
- 支持单张图像分割和批量图像分割
- 基于点提示的交互式分割
- 使用国内镜像源安装依赖，下载速度快
- 提供图形界面(GUI)和命令行两种操作方式
- 支持多种分割模式：全自动分割、点提示分割、框提示分割

## 环境配置

### 创建 Conda 环境

```bash
conda create -n pytorch_env python=3.9 pytorch torchvision torchaudio cpuonly -c https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/pytorch/ -y
```

### 配置国内镜像源

```bash
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/free/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/pytorch/
conda config --set show_channel_urls yes
```

### 安装依赖包

```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

或者直接安装:

```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple git+https://github.com/facebookresearch/segment-anything.git
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple opencv-python matplotlib PyQt6
```

## 使用方法

### 图形界面方式 (推荐)

```bash
python gui_app.py
```

图形界面提供了直观的操作方式，支持实时预览和多种参数设置。

### 命令行方式

#### 单张图像分割

```bash
python segment_tool.py --input <image_path> --mode <mode> --output <output_dir>
```

参数说明：
- `--input`: 输入图像路径
- `--mode`: 分割模式，可选值包括:
  - `auto`: 全自动分割模式（默认）
  - `point`: 点提示分割模式
  - `box`: 框提示分割模式
- `--output`: 结果保存文件夹（默认为 output）

#### 示例

处理单张图像，使用全自动分割模式：

```bash
python segment_tool.py --input test.jpg --mode auto --output results
```

## 工具说明

- 工具会自动下载 Segment Anything 模型（如果本地不存在）
- 默认使用 CPU 运行，如果有 GPU 会自动切换到 GPU
- 分割结果保存在指定的输出文件夹中
- 在全自动模式下，默认还会保存每个分割区域的独立图像

## 图形界面功能介绍

图形界面程序 (`gui_app.py`) 提供以下功能：

1. 直观的图像选择和输出目录设置
2. 三种分割模式选择:
   - 自动模式：生成所有可能的分割掩码
   - 点提示模式：以图像中心点为参考点进行分割
   - 框提示模式：对图像左上角1/4区域进行分割
3. 实时显示原图和分割结果
4. 处理过程日志记录
5. 进度条显示处理状态

在自动模式下，还有一个选项可以控制是否保存每个分割区域的独立图像。

## 注意事项

1. 首次运行时会自动下载模型文件，约 370MB
2. 模型文件会保存在 `weights` 文件夹下，文件名为 `sam_vit_b_01ec64.pth`
3. 分割结果会保存在指定的输出目录中
4. 如果需要重新下载模型，删除 `weights/sam_vit_b_01ec64.pth` 文件即可
5. 程序支持中文路径的图像文件处理