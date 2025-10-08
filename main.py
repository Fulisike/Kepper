"""
主程序文件
整合文件提取、HTML生成、资源复制和Web服务器功能
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from typing import Optional, Tuple

# 导入自定义模块
from utils.file_extractor import FileExtractor
from utils.html_generator import HtmlBookGenerator
from utils.resource_copier import ResourceCopier
from utils.web_server import WebServer


class MarkdownToHtmlProcessor:
    """Markdown转HTML处理器，整合所有功能"""
    
    def __init__(self, log_file: str = 'main.log'):
        """
        初始化处理器
        
        Args:
            log_file: 日志文件名
        """
        self.log_file = log_file
        self._setup_logging()
        
        # 初始化各个模块
        self.file_extractor = FileExtractor()
        self.resource_copier = ResourceCopier()
        self.html_generator = None
        self.web_server = None
    
    def _setup_logging(self):
        """设置日志配置"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
    
    def extract_files(self, source_dir: str, json_filename: str = 'file_structure.json') -> Tuple[dict, str]:
        """
        提取Markdown文件内容
        
        Args:
            source_dir: 源目录路径
            json_filename: 输出JSON文件名
            
        Returns:
            (文件结构数据, 保存的JSON文件名)
        """
        logging.info(f"开始提取文件内容从: {source_dir}")
        print(f"正在提取文件内容从: {source_dir}")
        
        file_data, saved_filename = self.file_extractor.extract_and_save(source_dir, json_filename)
        
        if file_data:
            print(f"文件内容提取完成，保存到: {saved_filename}")
            logging.info(f"文件内容提取完成，保存到: {saved_filename}")
        else:
            print("未找到任何Markdown文件")
            logging.warning("未找到任何Markdown文件")
        
        return file_data, saved_filename
    
    def generate_html(self, json_file: str, output_dir: str = "output", css_file: str = "styles.css") -> bool:
        """
        生成HTML书籍
        
        Args:
            json_file: JSON文件路径
            output_dir: 输出目录
            css_file: CSS文件路径
            
        Returns:
            生成是否成功
        """
        logging.info(f"开始生成HTML书籍，JSON文件: {json_file}")
        print(f"正在生成HTML书籍...")
        
        self.html_generator = HtmlBookGenerator(
            json_path=json_file,
            output_dir=output_dir,
            css_path=css_file
        )
        
        success = self.html_generator.generate()
        
        if success:
            print("HTML书籍生成完成")
            logging.info("HTML书籍生成完成")
        else:
            print("HTML书籍生成失败")
            logging.error("HTML书籍生成失败")
        
        return success
    
    def copy_resources(self, source_dir: str, output_dir: str) -> bool:
        """
        复制资源文件（res文件夹）
        
        Args:
            source_dir: 源目录路径
            output_dir: 输出目录路径
            
        Returns:
            复制是否成功
        """
        logging.info(f"开始复制资源文件从: {source_dir} 到: {output_dir}")
        print(f"正在复制资源文件...")
        
        success = self.resource_copier.copy_res_to_output(source_dir, output_dir)
        
        if success:
            print("资源文件复制完成")
            logging.info("资源文件复制完成")
        else:
            print("资源文件复制失败")
            logging.error("资源文件复制失败")
        
        return success
    
    def start_server(self, output_dir: str = "output", host: str = "127.0.0.1", port: int = 8000) -> None:
        """
        启动Web服务器
        
        Args:
            output_dir: 输出目录路径
            host: 服务器主机地址
            port: 服务器端口
        """
        logging.info(f"启动Web服务器: {host}:{port}")
        print(f"启动Web服务器: {host}:{port}")
        
        self.web_server = WebServer(output_dir, host, port)
        
        if self.web_server.check_output_dir():
            print(f"服务器将在 http://{host}:{port} 启动")
            self.web_server.start_server()
        else:
            print("无法启动服务器，输出目录无效")
            logging.error("无法启动服务器，输出目录无效")
    
    def process_complete_workflow(self, source_dir: str, output_dir: str = "output", 
                                json_filename: str = "file_structure.json", 
                                css_file: str = "styles.css",
                                start_server: bool = True,
                                host: str = "127.0.0.1",
                                port: int = 8000) -> bool:
        """
        执行完整的工作流程
        
        Args:
            source_dir: 源目录路径
            output_dir: 输出目录路径
            json_filename: JSON文件名
            css_file: CSS文件路径
            start_server: 是否启动服务器
            host: 服务器主机地址
            port: 服务器端口
            
        Returns:
            处理是否成功
        """
        print("=" * 50)
        print("开始Markdown转HTML完整工作流程")
        print("=" * 50)
        
        try:
            # 步骤1: 提取文件内容
            print("\n步骤1: 提取Markdown文件内容...")
            file_data, json_file = self.extract_files(source_dir, json_filename)
            if not file_data:
                print("提取失败，终止流程")
                return False
            
            # 步骤2: 生成HTML书籍
            print("\n步骤2: 生成HTML书籍...")
            if not self.generate_html(json_file, output_dir, css_file):
                print("HTML生成失败，终止流程")
                return False
            
            # 步骤3: 复制资源文件
            print("\n步骤3: 复制资源文件...")
            if not self.copy_resources(source_dir, output_dir):
                print("资源复制失败，但继续流程")
            
            # 步骤4: 启动服务器（可选）
            if start_server:
                print("\n步骤4: 启动Web服务器...")
                self.start_server(output_dir, host, port)
            else:
                print("\n步骤4: 跳过服务器启动")
                print(f"HTML书籍已生成在: {output_dir}")
                print(f"可以通过浏览器打开 {output_dir}/index.html 查看结果")
            
            print("\n" + "=" * 50)
            print("工作流程完成！")
            print("=" * 50)
            return True
            
        except Exception as e:
            print(f"工作流程执行出错: {e}")
            logging.error(f"工作流程执行出错: {e}")
            return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Markdown转HTML处理器')
    parser.add_argument('source_dir', help='源目录路径（包含Markdown文件的目录）')
    parser.add_argument('-o', '--output', default='output', help='输出目录路径（默认: output）')
    parser.add_argument('-j', '--json', default='file_structure.json', help='JSON文件名（默认: file_structure.json）')
    parser.add_argument('-c', '--css', default='styles.css', help='CSS文件路径（默认: styles.css）')
    parser.add_argument('--no-server', action='store_true', help='不启动Web服务器')
    parser.add_argument('--host', default='127.0.0.1', help='服务器主机地址（默认: 127.0.0.1）')
    parser.add_argument('-p', '--port', type=int, default=8000, help='服务器端口（默认: 8000）')
    
    args = parser.parse_args()
    
    # 检查源目录是否存在
    if not os.path.exists(args.source_dir):
        print(f"错误: 源目录不存在: {args.source_dir}")
        sys.exit(1)
    
    # 检查CSS文件是否存在
    if not os.path.exists(args.css):
        print(f"警告: CSS文件不存在: {args.css}")
        print("将使用默认样式")
    
    # 创建处理器并执行工作流程
    processor = MarkdownToHtmlProcessor()
    
    success = processor.process_complete_workflow(
        source_dir=args.source_dir,
        output_dir=args.output,
        json_filename=args.json,
        css_file=args.css,
        start_server=not args.no_server,
        host=args.host,
        port=args.port
    )
    
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
