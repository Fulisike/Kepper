import os
import json

def generate_html(content, title):
    """生成单个 HTML 页面基础结构"""
    html_template = '''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <link rel="stylesheet" href="styles.css">
        <title>{title}</title>
    </head>
    <body>
        <div class="sidebar">{sidebar}</div>
        <div class="content">
            <h1>{title}</h1>
            {content}
        </div>
        <script src="script.js"></script>
    </body>
    </html>
    '''
    return html_template.format(title=title, sidebar='', content=content)

def generate_sidebar(data, base_path):
    """生成HTML的侧边栏"""
    sidebar_html = '<ul>'
    for title, content in data.items():
        sidebar_html += f'<li><a href="{base_path}/{title}.html">{title}</a>'
        if isinstance(content, dict):
            sidebar_html += generate_sidebar(content, base_path)
        sidebar_html += '</li>'
    sidebar_html += '</ul>'
    return sidebar_html

def generate_chapters(data, base_dir):
    """生成章节内容及相应的 HTML 文件"""
    content_html = ""  # 初始化返回内容
    for title, sub_content in data.items():
        # 章节的 HTML 内容
        content_html += f'<h2>{title}</h2>'
        if isinstance(sub_content, dict):
            for sub_title, sub_sub_content in sub_content.items():
                if isinstance(sub_sub_content, dict):
                    # 递归处理子章节并确保目录存在
                    subdir_path = os.path.join(base_dir, title)
                    os.makedirs(subdir_path, exist_ok=True)
                    content_html += generate_chapters({sub_title: sub_sub_content}, subdir_path)
                else:
                    content_html += f'<h3>{sub_title}</h3><p>{sub_sub_content}</p>'
        else:
            content_html += f'<p>{sub_content}</p>'

        # 创建文件夹路径并生成 HTML 文件
        dir_path = os.path.join(base_dir, title)
        os.makedirs(dir_path, exist_ok=True)  # 确保目录存在
        file_path = os.path.join(dir_path, f"{title}.html")
        sidebar_html = generate_sidebar(data, '.')  # 生成侧边栏
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(generate_html(content_html, title))
        print(f"Generated HTML file: {file_path}")
    
    return content_html  # 返回生成的HTML内容

def generate_css():
    """生成 CSS 文件内容"""
    return '''
    body {
        font-family: Arial, sans-serif;
        margin: 0;
        padding: 0;
        display: flex;
    }
    
    .sidebar {
        width: 250px;
        background: #f4f4f4;
        padding: 10px;
        position: fixed;
        height: 100%;
        overflow-y: auto;
    }
    
    .sidebar ul {
        list-style-type: none;
        padding: 0;
    }
    
    .sidebar li {
        margin: 5px 0;
    }
    
    .sidebar a {
        text-decoration: none;
        color: #333;
    }
    
    .sidebar a:hover {
        text-decoration: underline;
    }
    
    .content {
        margin-left: 270px; /* Space for sidebar */
        padding: 10px;
        flex: 1;
    }
    '''

def generate_javascript():
    """生成 JavaScript 文件内容"""
    return '''
    // All your JavaScript code for dynamic features can be added here.
    '''

def main(json_file):
    # 读取 JSON 文件并解析为字典
    with open(json_file, 'r', encoding='utf-8') as f:
        directory_structure = json.load(f)

    # 创建目录用于存放生成的HTML文件
    output_dir = 'output'
    os.makedirs(output_dir, exist_ok=True)

    # 生成样式和脚本文件
    with open(os.path.join(output_dir, 'styles.css'), 'w', encoding='utf-8') as f:
        f.write(generate_css())
    
    with open(os.path.join(output_dir, 'script.js'), 'w', encoding='utf-8') as f:
        f.write(generate_javascript())

    # 生成 index.html 作为入口
    index_content = '<h1>目录</h1>'
    for title in directory_structure.keys():
        index_content += f'<h2><a href="{title}.html">{title}</a></h2>'
    
    with open(os.path.join(output_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(generate_html(index_content, 'Index'))
    
    # 生成章节内容和 HTML 文件
    generate_chapters(directory_structure, output_dir)

if __name__ == '__main__':
    json_file_path = 'directory_structure.json'  # 修改为你的 JSON 文件路径
    main(json_file_path)