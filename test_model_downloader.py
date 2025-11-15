#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import tempfile
import shutil
from model_downloader import check_and_download_model

def test_model_downloader():
    """测试模型下载功能"""
    # 创建临时目录用于测试
    temp_dir = tempfile.mkdtemp()
    model_path = os.path.join(temp_dir, 'sam_vit_b_01ec64.pth')
    
    try:
        print(f"测试模型下载功能，模型路径: {model_path}")
        # 测试下载功能
        check_and_download_model(model_path)
        
        # 检查文件是否下载成功
        if os.path.exists(model_path):
            file_size = os.path.getsize(model_path)
            print(f"模型下载成功，文件大小: {file_size} 字节")
            return True
        else:
            print("模型下载失败")
            return False
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        return False
    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir, ignore_errors=True)

if __name__ == "__main__":
    test_model_downloader()