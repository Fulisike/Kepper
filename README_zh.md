# Kepper

目前这是一个模块化的Markdown转HTML工具。

目标是将其打造为一个能自动将各种文件的信息按照文件层级结构转移到网页端，方便随时随地查看的工具。

## 模块结构

### 核心模块

1. **file_extractor.py** - 文件提取器模块
   - `FileExtractor` 类：提取Markdown文件内容并保存为JSON格式
   - 主要方法：
     - `extract_file_contents()`: 递归提取文件内容
     - `save_json()`: 保存为JSON文件
     - `get_extracted_filenames()`: 获取提取的文件名列表

2. **html_generator.py** - HTML书籍生成器模块
   - `HtmlBookGenerator` 类：根据JSON文件生成HTML书籍
   - 主要方法：
     - `generate()`: 生成完整的HTML书籍
     - `get_generated_filenames()`: 获取生成的文件名列表

3. **web_server.py** - Web服务器模块
   - `WebServer` 类：提供Flask Web服务器
   - 主要方法：
     - `start_server()`: 启动Web服务器
     - `check_output_dir()`: 检查输出目录

4. **resource_copier.py** - 资源文件复制模块
   - `ResourceCopier` 类：复制res文件夹等资源文件
   - 主要方法：
     - `copy_res_to_output()`: 复制所有res文件夹到输出目录
     - `find_res_folders()`: 查找源目录中的res文件夹

5. **main.py** - 主程序文件
   - `MarkdownToHtmlProcessor` 类：整合所有功能
   - 提供完整的工作流程

## 使用方法

### 命令行使用

```bash
# 基本使用（启动服务器）
python main.py /path/to/source/directory

# 指定输出目录
python main.py /path/to/source/directory -o my_output

# 不启动服务器
python main.py /path/to/source/directory --no-server

# 指定服务器端口
python main.py /path/to/source/directory -p 9000

# 完整参数示例
python main.py /path/to/source/directory -o output -j my_structure.json -c styles.css --host 0.0.0.0 -p 8080
```

### 编程使用

```python
from main import MarkdownToHtmlProcessor

# 创建处理器
processor = MarkdownToHtmlProcessor()

# 执行完整工作流程
processor.process_complete_workflow(
    source_dir="/path/to/source",
    output_dir="output",
    start_server=True,
    host="127.0.0.1",
    port=8000
)
```

### 单独使用模块

```python
# 使用文件提取器
from file_extractor import FileExtractor
extractor = FileExtractor()
file_data, json_file = extractor.extract_and_save("/path/to/source")

# 使用HTML生成器
from html_generator import HtmlBookGenerator
generator = HtmlBookGenerator("file_structure.json", "output")
generator.generate()

# 使用资源复制器
from resource_copier import ResourceCopier
copier = ResourceCopier()
copier.copy_res_to_output("/path/to/source", "output")

# 使用Web服务器
from web_server import WebServer
server = WebServer("output", "127.0.0.1", 8000)
server.start_server()
```

## 工作流程

1. **文件提取**：递归遍历源目录，提取所有Markdown文件内容
2. **JSON保存**：将文件结构保存为JSON格式
3. **HTML生成**：根据JSON文件生成带侧边栏的HTML书籍
4. **资源复制**：将源目录中的res文件夹复制到输出目录的对应位置
5. **服务器启动**：启动Web服务器托管生成的HTML书籍

## 依赖项

- Python 3.6+
- Flask
- Markdown

安装依赖：

```bash
pip install flask markdown
```

## 特性

- **模块化设计**：每个功能独立为模块，便于复用和维护
- **资源文件支持**：自动复制res文件夹到正确位置
- **命令行接口**：支持多种参数配置
- **编程接口**：提供Python API供其他程序调用
- **日志记录**：详细的日志记录便于调试
- **错误处理**：完善的错误处理和用户提示

## 文件说明

- `file_extractor.py` - 文件提取功能
- `html_generator.py` - HTML生成功能  
- `web_server.py` - Web服务器功能
- `resource_copier.py` - 资源文件复制功能
- `main.py` - 主程序入口
- `README_modules.md` - 本说明文档

## 注意事项

1. 确保源目录包含Markdown文件
2. CSS文件（styles.css）应该与脚本在同一目录
3. 输出目录会被清空重建
4. 资源文件复制会覆盖已存在的同名文件夹
5. 服务器默认运行在127.0.0.1:8000
