#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
离线 SAM 分割小工具
python segment_tool.py  --input input/cat.jpg  --mode auto
"""
import argparse, os, cv2, numpy as np, matplotlib.pyplot as plt
from segment_anything import sam_model_registry, SamAutomaticMaskGenerator, SamPredictor
import torch
from model_downloader import check_and_download_model

def show_mask(mask, ax, random_color=False):
    color = np.concatenate([np.random.random(3), np.array([0.6])], axis=0) if random_color else np.array([30/255, 144/255, 255/255, 0.6])
    h, w = mask.shape[-2:]
    mask_img = mask.reshape(h, w, 1) * color.reshape(1, 1, -1)
    ax.imshow(mask_img)

def save_masks(masks, out_path, image):
    """把 mask 画在图上并保存"""
    plt.figure(figsize=(image.shape[1]/100, image.shape[0]/100), dpi=100)
    plt.imshow(image)
    for mask in masks:
        show_mask(mask['segmentation'], plt.gca(), random_color=True)
    plt.axis('off')
    plt.savefig(out_path, bbox_inches='tight', pad_inches=0)
    plt.close()  # 关闭图形以释放内存
    print('Saved ->', out_path)

def auto_everything(image_path, model, out_dir, save_regions=True):
    """全自动模式：生成所有可能 mask"""
    # 处理中文路径问题
    image = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    mask_generator = SamAutomaticMaskGenerator(model)
    masks = mask_generator.generate(image)
    # 按稳定性得分排序
    masks = sorted(masks, key=lambda x: x['stability_score'], reverse=True)
    
    # 保存所有mask的组合图像
    out_path = os.path.join(out_dir, os.path.basename(image_path).rsplit('.', 1)[0] + '_auto.png')
    save_masks(masks, out_path, image)
    
    # 根据save_regions参数决定是否保存每个mask对应的区域图像
    if save_regions:
        # 保存每个mask对应的区域图像
        base_name = os.path.basename(image_path).rsplit('.', 1)[0]
        for i, mask in enumerate(masks):
            # 创建只包含当前mask区域的图像
            masked_image = np.zeros_like(image)
            mask_region = mask['segmentation']
            masked_image[mask_region] = image[mask_region]
            
            # 保存图像
            mask_out_path = os.path.join(out_dir, f'{base_name}_region_{i:03d}.png')
            plt.figure(figsize=(image.shape[1]/100, image.shape[0]/100), dpi=100)
            plt.imshow(masked_image)
            plt.axis('off')
            plt.savefig(mask_out_path, bbox_inches='tight', pad_inches=0)
            plt.close()
            print('Saved region ->', mask_out_path)

def prompt_mode(image_path, model, out_dir, mode='point'):
    """交互模式：点提示或框提示"""
    # 处理中文路径问题
    image = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    predictor = SamPredictor(model)
    predictor.set_image(image)

    h, w = image.shape[:2]
    if mode == 'point':
        # 取图片中心点作为示例
        input_point = np.array([[w//2, h//2]])
        input_label = np.array([1])   # 1 表示前景点
        masks, scores, _ = predictor.predict(point_coords=input_point,
                                             point_labels=input_label,
                                             multimask_output=True)
    else:  # box
        # 示例：左上角 1/4 区域当框
        input_box = np.array([0, 0, w//2, h//2])
        masks, scores, _ = predictor.predict(box=input_box,
                                             multimask_output=False)
    out_path = os.path.join(out_dir, os.path.basename(image_path).rsplit('.', 1)[0] + f'_{mode}.png')
    save_masks([{'segmentation': masks[np.argmax(scores)]}], out_path, image)

def main():
    parser = argparse.ArgumentParser(description='SAM 离线分割')
    parser.add_argument('--input',  required=True, help='单张图片路径')
    parser.add_argument('--mode',   choices=['auto', 'point', 'box'], default='auto')
    parser.add_argument('--output', default='output', help='结果保存文件夹')
    parser.add_argument('--weights',default='weights/sam_vit_b_01ec64.pth')
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print('Using device:', device)

    # 检查并下载模型
    check_and_download_model(args.weights)

    sam = sam_model_registry['vit_b'](checkpoint=args.weights)
    sam.to(device=device)

    if args.mode == 'auto':
        auto_everything(args.input, sam, args.output)
    else:
        prompt_mode(args.input, sam, args.output, mode=args.mode)

if __name__ == '__main__':
    main()