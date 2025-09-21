# 图片水印工具

一个命令行程序，用于从图片EXIF信息中提取拍摄日期并添加为水印。

## 功能特点

- 从图片的EXIF信息中提取拍摄日期（格式：YYYY-MM-DD）
- 支持自定义水印字体大小、颜色和位置
- 支持处理单个图片文件或整个目录下的所有图片
- 自动创建输出目录并保存添加水印后的图片

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 处理单个图片

```bash
python main.py image.jpg
```

### 处理整个目录

```bash
python main.py path/to/images
```

### 自定义参数

```bash
python main.py image.jpg --font-size 30 --font-color red --position bottom_right --opacity 128
```

## 参数说明

| 参数 | 描述 | 默认值 |
|------|------|--------|
| `image_path` | 图片文件或目录路径（必需） | - |
| `--font-size` | 水印字体大小 | 20 |
| `--font-color` | 水印字体颜色（支持颜色名称或RGB值） | white |
| `--position` | 水印位置（可选值：top_left, top_right, bottom_left, bottom_right, center） | bottom_right |
| `--opacity` | 水印透明度（0-255） | 128 |

## 颜色支持

### 预设颜色名称
- white
- black
- red
- green
- blue
- yellow
- cyan
- magenta

### RGB颜色值
可以直接使用RGB值指定颜色，例如：
- `--font-color "255,0,0"` (红色)
- `--font-color "0 255 0"` (绿色)

## 输出位置

处理后的图片将保存在原目录的 `原目录名_watermark` 子目录中，文件名格式为 `原文件名_watermark.原扩展名`。

## 注意事项

- 如果图片没有EXIF信息或无法解析EXIF日期，程序将使用当前日期作为水印
- 程序会自动尝试加载系统中的中文字体，如果无法加载则使用默认字体
- 支持的图片格式：jpg, jpeg, png, bmp, gif, tiff

## 示例

处理目录下所有图片，使用红色水印文本，字体大小为30，位置居中：

```bash
python main.py ./images --font-size 30 --font-color red --position center
```