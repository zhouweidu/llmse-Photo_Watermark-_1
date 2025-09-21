#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import argparse
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import glob


def get_image_exif_date(image_path):
    """获取图片的EXIF信息中的拍摄日期"""
    try:
        img = Image.open(image_path)
        exif_data = img._getexif()
        if exif_data:
            # 36867是EXIF中拍摄日期的标签
            if 36867 in exif_data:
                date_str = exif_data[36867]
                # 通常日期格式为：2023:10:05 14:30:22
                try:
                    date_obj = datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
                    # 返回年月日格式
                    return date_obj.strftime('%Y-%m-%d')
                except ValueError:
                    # 如果日期格式不符合预期，尝试其他格式
                    try:
                        date_obj = datetime.strptime(date_str.split(' ')[0], '%Y:%m:%d')
                        return date_obj.strftime('%Y-%m-%d')
                    except:
                        pass
        # 如果没有EXIF信息或无法解析，返回当前日期
        return datetime.now().strftime('%Y-%m-%d')
    except Exception as e:
        print(f"获取EXIF信息时出错: {e}")
        return datetime.now().strftime('%Y-%m-%d')


def add_watermark(image_path, output_path, watermark_text, font_size=20, font_color=(255, 255, 255), position='bottom_right', opacity=128):
    """给图片添加水印"""
    try:
        # 打开图片
        img = Image.open(image_path).convert('RGBA')
        # 创建一个可以在原图片上绘制的对象
        draw = ImageDraw.Draw(img, 'RGBA')
        
        # 获取图片尺寸
        width, height = img.size
        
        # 尝试加载中文字体，否则使用默认字体
        try:
            # 尝试使用系统中文字体
            if os.name == 'nt':  # Windows系统
                font = ImageFont.truetype('simhei.ttf', font_size)
            else:  # Linux/Mac系统
                font = ImageFont.truetype('WenQuanYi Micro Hei', font_size)
        except:
            # 如果无法加载中文字体，使用默认字体
            font = ImageFont.load_default()
        
        # 获取水印文本的尺寸
        text_width, text_height = draw.textbbox((0, 0), watermark_text, font=font)[2:4]
        
        # 根据位置参数确定水印位置
        margin = 10  # 边距
        if position == 'top_left':
            x, y = margin, margin
        elif position == 'top_right':
            x, y = width - text_width - margin, margin
        elif position == 'bottom_left':
            x, y = margin, height - text_height - margin
        elif position == 'center':
            x, y = (width - text_width) // 2, (height - text_height) // 2
        else:  # bottom_right (默认)
            x, y = width - text_width - margin, height - text_height - margin
        
        # 确保颜色是RGBA格式
        if len(font_color) == 3:
            font_color = font_color + (opacity,)
        elif len(font_color) == 4:
            font_color = (font_color[0], font_color[1], font_color[2], opacity)
        
        # 绘制水印
        draw.text((x, y), watermark_text, font=font, fill=font_color)
        
        # 保存图片，确保保存为RGB格式以支持更多查看器
        if img.mode == 'RGBA':
            img = img.convert('RGB')
        
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 保存带有水印的图片
        img.save(output_path)
        print(f"已保存水印图片到: {output_path}")
        return True
    except Exception as e:
        print(f"处理图片时出错 {image_path}: {e}")
        return False


def main():
    """主函数"""
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='给图片添加EXIF拍摄日期水印')
    
    # 添加必要的参数
    parser.add_argument('image_path', help='图片文件或目录路径')
    
    # 添加可选参数
    parser.add_argument('--font-size', type=int, default=20, help='水印字体大小（默认: 20）')
    parser.add_argument('--font-color', type=str, default='white', help='水印字体颜色（默认: white）')
    parser.add_argument('--position', choices=['top_left', 'top_right', 'bottom_left', 'bottom_right', 'center'], 
                        default='bottom_right', help='水印位置（默认: bottom_right）')
    parser.add_argument('--opacity', type=int, default=128, help='水印透明度（0-255，默认: 128）')
    
    # 解析命令行参数
    args = parser.parse_args()
    
    # 定义颜色映射
    color_map = {
        'white': (255, 255, 255),
        'black': (0, 0, 0),
        'red': (255, 0, 0),
        'green': (0, 255, 0),
        'blue': (0, 0, 255),
        'yellow': (255, 255, 0),
        'cyan': (0, 255, 255),
        'magenta': (255, 0, 255)
    }
    
    # 获取字体颜色
    if args.font_color.lower() in color_map:
        font_color = color_map[args.font_color.lower()]
    else:
        # 尝试将用户输入的颜色字符串转换为RGB元组
        try:
            # 支持格式如 "255,255,255" 或 "255 255 255"
            color_values = [int(c.strip()) for c in args.font_color.replace(',', ' ').split()]
            if len(color_values) == 3 and all(0 <= c <= 255 for c in color_values):
                font_color = tuple(color_values)
            else:
                print(f"无效的颜色值: {args.font_color}，使用默认颜色白色")
                font_color = color_map['white']
        except:
            print(f"无效的颜色值: {args.font_color}，使用默认颜色白色")
            font_color = color_map['white']
    
    # 处理输入路径
    input_path = os.path.abspath(args.image_path)
    
    # 确定输出目录
    if os.path.isfile(input_path):
        # 如果输入是文件，输出目录是该文件所在目录的_watermark子目录
        input_dir = os.path.dirname(input_path)
        output_dir = os.path.join(input_dir, os.path.basename(input_dir) + '_watermark')
        
        # 获取图片的EXIF日期
        watermark_text = get_image_exif_date(input_path)
        
        # 确定输出文件路径
        file_name = os.path.basename(input_path)
        file_base, file_ext = os.path.splitext(file_name)
        output_path = os.path.join(output_dir, f"{file_base}_watermark{file_ext}")
        
        # 添加水印
        add_watermark(input_path, output_path, watermark_text, args.font_size, font_color, args.position, args.opacity)
        
    elif os.path.isdir(input_path):
        # 如果输入是目录，处理目录下所有图片文件
        output_dir = os.path.join(input_path, os.path.basename(input_path) + '_watermark')
        
        # 支持的图片格式
        image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.gif', '*.tiff']
        
        # 收集所有图片文件
        image_files = []
        for ext in image_extensions:
            image_files.extend(glob.glob(os.path.join(input_path, ext), recursive=False))
        
        # 如果没有找到图片文件，尝试不区分大小写搜索
        if not image_files:
            for ext in image_extensions:
                image_files.extend(glob.glob(os.path.join(input_path, ext.upper()), recursive=False))
        
        if not image_files:
            print(f"在目录 {input_path} 中未找到图片文件")
            return
        
        print(f"找到 {len(image_files)} 个图片文件，开始处理...")
        
        # 处理每个图片文件
        success_count = 0
        for image_file in image_files:
            # 获取图片的EXIF日期
            watermark_text = get_image_exif_date(image_file)
            
            # 确定输出文件路径
            file_name = os.path.basename(image_file)
            file_base, file_ext = os.path.splitext(file_name)
            output_path = os.path.join(output_dir, f"{file_base}_watermark{file_ext}")
            
            # 添加水印
            if add_watermark(image_file, output_path, watermark_text, args.font_size, font_color, args.position, args.opacity):
                success_count += 1
        
        print(f"处理完成，成功添加水印的图片数量: {success_count}/{len(image_files)}")
        
    else:
        print(f"无效的路径: {input_path}")
        return


if __name__ == '__main__':
    main()