import os
import json
import logging

# 设置日志格式
logging.basicConfig(filename='file_extractor.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def extract_file_contents(root_path):
    """递归遍历目录，提取文件路径及内容"""
    file_structure = {}
    
    if not os.path.exists(root_path):
        logging.error(f"Provided path does not exist: {root_path}")
        return file_structure

    for root, _, files in os.walk(root_path):
        # 获取当前目录相对根目录的路径
        relative_dir = os.path.relpath(root, root_path)  # 例如: "Day01-20"
        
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
                        valid_files[file] = content
                except Exception as e:
                    logging.error(f"Failed to read file {file_path}: {e}")
        
        # 只有当目录中包含有效文件时才添加到file_structure中
        if valid_files:
            # 如果相对目录不是根目录，确保在file_structure中有对应的字典
            if relative_dir not in file_structure:
                file_structure[relative_dir] = {}
            file_structure[relative_dir] = valid_files

    return file_structure

def save_json(data, base_filename='file_structure.json'):
    """保存数据到JSON文件，如果文件已存在，自动更名"""
    filename = base_filename
    counter = 1
    while os.path.exists(filename):
        filename = f"file_structure{counter}.json"
        counter += 1

    with open(filename, 'w', encoding='utf-8') as json_file:
        json.dump(data, json_file, ensure_ascii=False, indent=4)
    
    logging.info(f"File information saved to {filename}")

def main():
    absolute_path = input("Enter the absolute path of the directory: ").strip()
    file_info = extract_file_contents(absolute_path)
    
    # 保存结果到 JSON 文件
    save_json(file_info)

if __name__ == "__main__":
    main()