import os
import markdown

def markdown_to_html(markdown_lines, file_path):
    """将Markdown内容转换为HTML，处理链接和图片的路径."""
    
    # 获取文件的目录
    base_dir = os.path.dirname(os.path.abspath(file_path))
    
    # 合并传入的行，形成完整的Markdown文本
    markdown_content = "\n".join(markdown_lines)
    
    # 自定义转换函数，处理链接和图片
    def custom_link_handler(text):
        # 解析Markdown生成HTML
        html = markdown.markdown(text, extensions=['extra'])  # 使用markdown库转换

        # 替换绝对路径为相对路径
        for line in html.splitlines():
            # 查找<img>和<a>标签以处理路径
            if '<img ' in line or '<a ' in line:
                # 处理图片和链接
                start_index = 0
                while True:
                    start_index = line.find('src="', start_index)
                    if start_index == -1:
                        break
                    start_index += 5  # 往后移动到路径的开头

                    end_index = line.find('"', start_index)
                    original_path = line[start_index:end_index]

                    # 判断路径是绝对路径还是相对路径
                    if original_path.startswith(('http://', 'https://')):
                        # 对于绝对URL，直接保留
                        new_path = original_path
                    else:
                        # 处理为相对路径
                        new_path = os.path.relpath(original_path, base_dir)

                    # 替换路径
                    line = line[:start_index - 5] + new_path + line[end_index:]  # -5是为了考虑 'src="'

                html = html.replace(line, line)  # 更新处理后的路径
        return html

    # 处理Markdown内容并返回HTML
    html_output = custom_link_handler(markdown_content)
    
    return html_output

# 示例用法
if __name__ == "__main__":
    example_lines = [
        "# Title",
        "This is a paragraph with an [inline link](http://example.com).",
        "![Image](absolute/path/to/image.png)",
        "Another paragraph."
    ]
    
    file_path = "/absolute/path/to/example.md"
    
    html_result = markdown_to_html(example_lines, file_path)
    print(html_result)