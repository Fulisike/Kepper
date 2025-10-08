"""
资源文件复制模块
用于将原始文件夹中的res文件夹（图片资源）复制到output文件夹的对应位置
"""

import os
import shutil
import logging
from pathlib import Path
from typing import List, Dict, Tuple


class ResourceCopier:
    """资源文件复制器类，用于复制图片等资源文件到正确位置"""
    
    def __init__(self, log_file: str = 'resource_copier.log'):
        """
        初始化资源复制器
        
        Args:
            log_file: 日志文件名
        """
        self.log_file = log_file
        self._setup_logging()
    
    def _setup_logging(self):
        """设置日志配置"""
        logging.basicConfig(
            filename=self.log_file, 
            level=logging.INFO, 
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
    
    def find_res_folders(self, source_dir: str) -> List[Tuple[str, str]]:
        """
        在源目录中查找所有res文件夹
        
        Args:
            source_dir: 源目录路径
            
        Returns:
            (res文件夹路径, 相对路径)的元组列表
        """
        res_folders = []
        source_path = Path(source_dir)
        
        if not source_path.exists():
            logging.error(f"Source directory does not exist: {source_dir}")
            return res_folders
        
        for root, dirs, files in os.walk(source_path):
            if 'res' in dirs:
                res_path = os.path.join(root, 'res')
                relative_path = os.path.relpath(root, source_dir)
                res_folders.append((res_path, relative_path))
                logging.info(f"Found res folder: {res_path} (relative: {relative_path})")
        
        return res_folders
    
    def copy_res_to_output(self, source_dir: str, output_dir: str) -> bool:
        """
        将源目录中的res文件夹复制到输出目录的对应位置
        
        Args:
            source_dir: 源目录路径
            output_dir: 输出目录路径
            
        Returns:
            复制是否成功
        """
        source_path = Path(source_dir)
        output_path = Path(output_dir)
        
        if not source_path.exists():
            logging.error(f"Source directory does not exist: {source_dir}")
            return False
        
        if not output_path.exists():
            logging.error(f"Output directory does not exist: {output_dir}")
            return False
        
        res_folders = self.find_res_folders(source_dir)
        
        if not res_folders:
            logging.info("No res folders found in source directory")
            return True
        
        success_count = 0
        for res_path, relative_path in res_folders:
            try:
                # 构建目标路径
                if relative_path == '.':
                    # 根目录下的res文件夹
                    target_path = output_path / 'res'
                else:
                    # 子目录下的res文件夹
                    target_path = output_path / relative_path / 'res'
                
                # 确保目标目录存在
                target_path.parent.mkdir(parents=True, exist_ok=True)
                
                # 如果目标res文件夹已存在，先删除
                if target_path.exists():
                    shutil.rmtree(target_path)
                    logging.info(f"Removed existing res folder: {target_path}")
                
                # 复制res文件夹
                shutil.copytree(res_path, target_path)
                logging.info(f"Copied res folder from {res_path} to {target_path}")
                print(f"Copied res folder: {relative_path}/res")
                success_count += 1
                
            except Exception as e:
                logging.error(f"Failed to copy res folder {res_path}: {e}")
                print(f"Error copying res folder {relative_path}/res: {e}")
        
        print(f"Successfully copied {success_count}/{len(res_folders)} res folders")
        return success_count == len(res_folders)
    
    def copy_specific_res_folder(self, source_res_path: str, target_output_dir: str, relative_path: str = "") -> bool:
        """
        复制特定的res文件夹到输出目录
        
        Args:
            source_res_path: 源res文件夹路径
            target_output_dir: 目标输出目录
            relative_path: 在输出目录中的相对路径
            
        Returns:
            复制是否成功
        """
        source_path = Path(source_res_path)
        output_path = Path(target_output_dir)
        
        if not source_path.exists():
            logging.error(f"Source res folder does not exist: {source_res_path}")
            return False
        
        if not output_path.exists():
            logging.error(f"Output directory does not exist: {target_output_dir}")
            return False
        
        try:
            # 构建目标路径
            if relative_path:
                target_path = output_path / relative_path / 'res'
            else:
                target_path = output_path / 'res'
            
            # 确保目标目录存在
            target_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 如果目标res文件夹已存在，先删除
            if target_path.exists():
                shutil.rmtree(target_path)
                logging.info(f"Removed existing res folder: {target_path}")
            
            # 复制res文件夹
            shutil.copytree(source_path, target_path)
            logging.info(f"Copied res folder from {source_path} to {target_path}")
            print(f"Copied res folder to: {target_path}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to copy res folder {source_res_path}: {e}")
            print(f"Error copying res folder: {e}")
            return False
    
    def get_res_folder_mapping(self, source_dir: str) -> Dict[str, str]:
        """
        获取源目录中res文件夹的映射关系
        
        Args:
            source_dir: 源目录路径
            
        Returns:
            相对路径到res文件夹路径的映射
        """
        mapping = {}
        res_folders = self.find_res_folders(source_dir)
        
        for res_path, relative_path in res_folders:
            mapping[relative_path] = res_path
        
        return mapping


def main():
    """主函数，用于命令行调用"""
    copier = ResourceCopier()
    
    source_dir = input("Enter the source directory path: ").strip()
    output_dir = input("Enter the output directory path: ").strip()
    
    if copier.copy_res_to_output(source_dir, output_dir):
        print("Resource copying completed successfully!")
    else:
        print("Resource copying failed. Check the log file for details.")


if __name__ == "__main__":
    main()
