"""
使用示例脚本
展示如何使用模块化的Markdown转HTML工具
"""

from main import MarkdownToHtmlProcessor
from utils.file_extractor import FileExtractor
from utils.html_generator import HtmlBookGenerator
from utils.resource_copier import ResourceCopier
from utils.web_server import WebServer


def example_complete_workflow():
    """示例：完整工作流程"""
    print("=== 完整工作流程示例 ===")
    
    # 创建处理器
    processor = MarkdownToHtmlProcessor()
    
    # 执行完整工作流程（不启动服务器）
    success = processor.process_complete_workflow(
        source_dir=".",  # 当前目录
        output_dir="example_output",
        start_server=False  # 不启动服务器
    )
    
    if success:
        print("完整工作流程执行成功！")
    else:
        print("完整工作流程执行失败！")


def example_individual_modules():
    """示例：单独使用各个模块"""
    print("\n=== 单独使用模块示例 ===")
    
    # 1. 使用文件提取器
    print("1. 提取文件内容...")
    extractor = FileExtractor()
    file_data, json_file = extractor.extract_and_save(".", "example_structure.json")
    print(f"   提取完成，保存到: {json_file}")
    
    # 2. 使用HTML生成器
    print("2. 生成HTML书籍...")
    generator = HtmlBookGenerator(json_file, "example_output")
    success = generator.generate()
    print(f"   HTML生成{'成功' if success else '失败'}")
    
    # 3. 使用资源复制器
    print("3. 复制资源文件...")
    copier = ResourceCopier()
    success = copier.copy_res_to_output(".", "example_output")
    print(f"   资源复制{'成功' if success else '失败'}")
    
    # 4. 使用Web服务器（仅创建，不启动）
    print("4. 创建Web服务器...")
    server = WebServer("example_output", "127.0.0.1", 8000)
    if server.check_output_dir():
        print("   Web服务器配置成功")
    else:
        print("   Web服务器配置失败")


def example_programmatic_usage():
    """示例：编程方式使用"""
    print("\n=== 编程方式使用示例 ===")
    
    # 创建处理器
    processor = MarkdownToHtmlProcessor()
    
    # 分步执行
    print("步骤1: 提取文件...")
    file_data, json_file = processor.extract_files(".", "programmatic_structure.json")
    
    if file_data:
        print("步骤2: 生成HTML...")
        success = processor.generate_html(json_file, "programmatic_output")
        
        if success:
            print("步骤3: 复制资源...")
            processor.copy_resources(".", "programmatic_output")
            
            print("步骤4: 启动服务器...")
            # 注意：这会阻塞程序，实际使用时可能需要异步处理
            # processor.start_server("programmatic_output")
            print("   服务器配置完成（未启动）")
        else:
            print("HTML生成失败")
    else:
        print("文件提取失败")


if __name__ == "__main__":
    print("Markdown转HTML工具使用示例")
    print("=" * 50)
    
    # 运行示例
    example_complete_workflow()
    example_individual_modules()
    example_programmatic_usage()
    
    print("\n" + "=" * 50)
    print("示例运行完成！")
    print("查看生成的 example_output 目录了解结果")
