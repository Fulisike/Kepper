import json
import os
import shutil
from pathlib import Path

class HtmlBookGenerator:
    """
    根据目录结构的 JSON 文件，生成一个带侧边栏导航的静态 HTML book。
    """

    def __init__(self, json_path, output_dir="output", css_path="styles.css"):
        """
        初始化生成器。

        :param json_path: 输入的 JSON 文件路径。
        :param output_dir: 输出 HTML 项目的目录名。
        :param css_path: CSS 样式文件路径。
        """
        self.json_path = Path(json_path)
        self.output_dir = Path(output_dir)
        self.css_path = Path(css_path)
        self.structure_data = self._load_json()
        
        # HTML 页面模板
        self.html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <link rel="stylesheet" href="{css_path}">
</head>
<body>
    <div class="container">
        <aside class="sidebar">
            <nav class="nav-menu">
                <h2>目录</h2>
                {sidebar_html}
            </nav>
        </aside>

        <main class="main-content">
            <h1>{title}</h1>
            <p>{content}</p>
        </main>
    </div>
</body>
</html>
"""

    def _load_json(self):
        """加载并返回 JSON 数据。"""
        try:
            with open(self.json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"错误：无法加载或解析 JSON 文件 {self.json_path}。 {e}")
            return None

    def _sanitize_name(self, name):
        """将标题转换为安全的文件或目录名。"""
        return "".join(c for c in name if c.isalnum() or c in (' ', '.', '_', '-')).rstrip().replace(' ', '_')

    # --- 主要修改部分 ---
    def _generate_sidebar_html(self, data, current_path_parts):
        """
        递归生成侧边栏的 HTML <ul> 列表。
        非叶子节点（目录）将显示为加粗的文本，叶子节点（页面）将是可点击的链接。

        :param data: 当前处理的目录结构（字典）。
        :param current_path_parts: 当前 HTML 页面相对于输出根目录的路径部分列表。
        :return: 侧边栏的 HTML 字符串。
        """
        depth = len(current_path_parts)
        path_to_root = '../' * (depth - 1) if depth > 0 else './'
        if path_to_root == './': # 修正根目录下的路径
            css_relative_path_base = ''
        else:
            css_relative_path_base = path_to_root[:-1]

        def build_list(sub_data, path_prefix_parts):
            html = "<ul>\n"
            for key, value in sub_data.items():
                sanitized_key = self._sanitize_name(key)
                item_path_parts = path_prefix_parts + [sanitized_key]
                
                if isinstance(value, dict):
                    # 如果是字典（非叶子节点），则创建一个不可点击的加粗标题
                    html += f'<li><strong>{key}</strong>\n'
                    # 递归构建子列表
                    html += build_list(value, item_path_parts)
                    html += '</li>\n'
                else:
                    # 如果是字符串（叶子节点），则创建一个可点击的链接
                    # 修正：当文件在根目录时，不需要前缀
                    href_parts = [css_relative_path_base] + item_path_parts
                    print(href_parts)
                    href = "/".join(href_parts) + ".html"
                    # 移除可能的多余斜杠
                    href = href.lstrip('/')

                    html += f'<li><a href="{href}">{key}</a></li>\n'
            html += "</ul>\n"
            return html

        return build_list(data, [])
    # --- 修改结束 ---

    def _generate_pages_recursively(self, data, current_path_parts):
        """
        递归遍历数据，生成对应的 HTML 文件和目录。

        :param data: 当前处理的目录结构（字典或字符串）。
        :param current_path_parts: 当前在输出目录中的路径部分列表。
        """
        for key, value in data.items():
            sanitized_key = self._sanitize_name(key)
            new_path_parts = current_path_parts + [sanitized_key]

            if isinstance(value, dict):
                self._generate_pages_recursively(value, new_path_parts)
            else:
                new_path_parts[-1] += '.html'
                page_path = self.output_dir.joinpath(*new_path_parts)#.with_suffix('.html')
                page_path.parent.mkdir(parents=True, exist_ok=True)
                
                # 为当前页面生成侧边栏 HTML
                sidebar_html = self._generate_sidebar_html(self.structure_data, new_path_parts)

                # 计算 CSS 文件的相对路径
                depth = len(new_path_parts)
                css_relative_path = ('../' * (depth - 1)) + self.css_path.name
                
                content_html = self.html_template.format(
                    title=key,
                    css_path=css_relative_path,
                    sidebar_html=sidebar_html,
                    content=value
                )

                with open(page_path, 'w', encoding='utf-8') as f:
                    f.write(content_html)
                print(f"已生成页面: {page_path}")

    def generate(self):
        """
        执行整个 HTML book 的生成过程。
        """
        if not self.structure_data:
            print("因 JSON 数据加载失败，已停止生成。")
            return

        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
            print(f"已清理旧的输出目录: {self.output_dir}")
        self.output_dir.mkdir(parents=True)

        try:
            shutil.copy(self.css_path, self.output_dir)
            print(f"已复制 CSS 文件到: {self.output_dir}")
        except FileNotFoundError:
            print(f"警告: 未找到 CSS 文件 {self.css_path}。将不会复制样式文件。")

        print("开始生成 HTML 页面...")
        self._generate_pages_recursively(self.structure_data, [])
        
        self._create_index_redirect()

        print("\nHTML book 生成成功！")
        print(f"项目已生成在 '{self.output_dir}' 目录下。")
        
    def _create_index_redirect(self):
        """创建一个 index.html，用于重定向到书的第一页。"""
        if not self.structure_data:
            return
            
        first_item_key = next(iter(self.structure_data))
        first_item_value = self.structure_data[first_item_key]
        
        target_path_parts = [self._sanitize_name(first_item_key)]

        current_level = first_item_value
        while isinstance(current_level, dict):
            key = next(iter(current_level))
            target_path_parts.append(self._sanitize_name(key))
            current_level = current_level[key]

        redirect_url = "/".join(target_path_parts) + ".html"
        
        index_html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>正在跳转...</title>
    <meta http-equiv="refresh" content="0; url={redirect_url}" />
</head>
<body>
    <p>如果没有自动跳转，请 <a href="{redirect_url}">点击这里</a>。</p>
</body>
</html>
"""
        index_path = self.output_dir / "index.html"
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(index_html_content)
        print(f"已创建入口文件: {index_path}，将自动跳转到第一页。")


if __name__ == '__main__':
    JSON_FILE = "directory_structure.json"
    CSS_FILE = "styles.css"
    OUTPUT_FOLDER = "output"

    if not os.path.exists(JSON_FILE) or not os.path.exists(CSS_FILE):
        print(f"错误：请确保 {JSON_FILE} 和 {CSS_FILE} 文件与此脚本在同一目录下。")
    else:
        generator = HtmlBookGenerator(
            json_path=JSON_FILE,
            output_dir=OUTPUT_FOLDER,
            css_path=CSS_FILE
        )
        generator.generate()