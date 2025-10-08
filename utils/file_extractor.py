"""
文件提取器模块
用于递归遍历目录，提取Markdown文件内容并保存为JSON格式
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Any


class FileExtractor:
    """文件提取器类，用于提取目录中的Markdown文件内容"""
    
    def __init__(self, keep_json = False, log_file: str = 'file_extractor.log'):
        """
        初始化文件提取器
        
        Args:
            log_file: 日志文件名
        """
        self.log_file = log_file
        self.keep_json = keep_json
        self._setup_logging()
    
    def _setup_logging(self):
        """设置日志配置"""
        logging.basicConfig(
            filename=self.log_file, 
            level=logging.INFO, 
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
    
    def extract_file_contents(self, root_path: str) -> Dict[str, Any]:
        """
        递归遍历目录，提取文件路径及内容
        
        Args:
            root_path: 要提取的根目录路径
            
        Returns:
            包含文件结构的字典
        """
        file_structure = {}
        
        if not os.path.exists(root_path):
            logging.error(f"Provided path does not exist: {root_path}")
            return file_structure

        for root, _, files in os.walk(root_path):
            # 检查当前目录中是否存在任何 .md 文件
            if not any(file.endswith('.md') for file in files):
                logging.info(f"Skipping directory with no .md files: {root}")
                continue

            # 获取当前目录相对根目录的路径
            relative_dir = os.path.relpath(root, root_path)
            
            # 收集当前目录中符合条件的文件
            valid_files = {}
            for file in files:
                if file.endswith('.md') or file.endswith('.txt'):
                    file_path = os.path.join(root, file)
                    logging.info(f"Processing file: {file_path}")

                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            # 逐行读取文件内容并存储
                            content = [line.strip() for line in f]
                            # 文件名作为键，内容列表作为值
                            if file.endswith('.md'):
                                file = file[:-3]
                            elif file.endswith('.txt'):
                                file = file[:-4]
                            valid_files[file] = content
                    except Exception as e:
                        logging.error(f"Failed to read file {file_path}: {e}")
            
            # 只有当目录中包含有效文件时才添加到file_structure中
            if valid_files:
                if relative_dir not in file_structure:
                    file_structure[relative_dir] = {}
                file_structure[relative_dir] = valid_files

        return file_structure

    def save_json(self, data: Dict[str, Any], base_filename: str = 'file_structure.json') -> str:
        """
        保存数据到JSON文件，如果文件已存在，自动更名
        
        Args:
            data: 要保存的数据
            base_filename: 基础文件名
            
        Returns:
            实际保存的文件名
        """
        filename = base_filename
        if self.keep_json:
            counter = 1
            while os.path.exists(filename):
                filename = f"file_structure{counter}.json"
                counter += 1

        with open(filename, 'w', encoding='utf-8') as json_file:
            json.dump(data, json_file, ensure_ascii=False, indent=4)
        
        logging.info(f"File information saved to {filename}")
        return filename

    def get_extracted_filenames(self, data: Dict[str, Any]) -> List[str]:
        """
        从提取的数据中获取所有文件名
        
        Args:
            data: 文件结构数据
            
        Returns:
            文件名列表
        """
        filenames = []
        for directory, files in data.items():
            if isinstance(files, dict):
                for filename in files.keys():
                    if filename.endswith('.md'):
                        # 移除.md扩展名
                        name_without_ext = filename[:-3]
                        filenames.append(name_without_ext)
        return filenames

    def extract_and_save(self, root_path: str, output_filename: str = 'file_structure.json') -> tuple[Dict[str, Any], str]:
        """
        提取文件内容并保存到JSON文件
        
        Args:
            root_path: 要提取的根目录路径
            output_filename: 输出JSON文件名
            
        Returns:
            (文件结构数据, 保存的文件名)
        """
        file_info = self.extract_file_contents(root_path)
        
        if file_info:
            saved_filename = self.save_json(file_info, output_filename)
            return file_info, saved_filename
        else:
            logging.warning("Extraction resulted in empty data. No JSON file was created.")
            return file_info, ""


def main():
    """主函数，用于命令行调用"""
    extractor = FileExtractor()
    absolute_path = input("Enter the absolute path of the directory: ").strip()
    file_info, saved_filename = extractor.extract_and_save(absolute_path)
    
    if file_info:
        print(f"File information saved to {saved_filename}")
    else:
        print("No directories with markdown files were found. Nothing to save.")


if __name__ == "__main__":
    main()
