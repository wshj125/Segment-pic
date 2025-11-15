#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Segment Anything Model 下载工具
"""

import os
import urllib.request
from tqdm import tqdm

def download_model(url, path):
    """下载模型文件并显示进度条"""
    print(f"模型文件不存在，正在从 {url} 下载模型...")
    
    # 创建目录
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    # 下载文件并显示进度
    with tqdm(unit='B', unit_scale=True, unit_divisor=1024) as t:
        def progress_hook(block_num, block_size, total_size):
            if total_size > 0:
                t.total = total_size
                t.update(block_num * block_size - t.n)
        
        urllib.request.urlretrieve(url, path, reporthook=progress_hook)
    print("模型下载完成!")

def check_and_download_model(model_path):
    """检查模型是否存在，如果不存在则下载"""
    if os.path.exists(model_path):
        return
    
    # 模型下载链接
    model_urls = {
        'weights/sam_vit_b_01ec64.pth': 'https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth',
        'weights/sam_vit_l_0b3195.pth': 'https://dl.fbaipublicfiles.com/segment_anything/sam_vit_l_0b3195.pth',
        'weights/sam_vit_h_4b8939.pth': 'https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth'
    }
    
    # 确保weights目录存在
    os.makedirs('weights', exist_ok=True)
    
    # 获取模型文件名
    model_filename = os.path.basename(model_path)
    default_model_path = f'weights/{model_filename}'
    
    # 检查是否是已知模型
    if model_path in model_urls:
        download_model(model_urls[model_path], model_path)
    elif default_model_path in model_urls:
        download_model(model_urls[default_model_path], model_path)
    else:
        # 默认使用vit_b模型
        print(f"未知模型路径 {model_path}，将下载默认的vit_b模型...")
        download_model(model_urls['weights/sam_vit_b_01ec64.pth'], 'weights/sam_vit_b_01ec64.pth')