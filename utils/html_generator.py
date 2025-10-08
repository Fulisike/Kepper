"""
HTML书籍生成器模块
根据目录结构的JSON文件，生成带侧边栏导航的静态HTML书籍
"""

import json
import os
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
import markdown


class HtmlBookGenerator:
    """
    根据目录结构的 JSON 文件，生成一个带侧边栏导航的静态 HTML book。
    """

    def __init__(self, json_path: str, output_dir: str = "output", css_path: str = "styles.css"):
        """
        初始化生成器。

        Args:
            json_path: 输入的 JSON 文件路径
            output_dir: 输出 HTML 项目的目录名
            css_path: CSS 样式文件路径
        """
        self.json_path = Path(json_path)
        self.output_dir = Path(output_dir)
        self.css_path = Path(css_path)
        self.structure_data = self._load_json()
        
        self.html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css">
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.js"></script>
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/contrib/auto-render.min.js" 
            onload="renderMathInElement(document.body, {{delimiters: [
            {{left: '$$', right: '$$', display: true}}, 
            {{left: '$', right: '$', display: false}}
        ]}});"></script>
    <link rel="stylesheet" href={css_path}>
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
            <div class="markdown-body">
                {content}
            </div>
        </main>
    </div>
</body>
</html>
"""

    def _load_json(self) -> Optional[Dict[str, Any]]:
        """加载并返回 JSON 数据。"""
        try:
            with open(self.json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"错误：无法加载或解析 JSON 文件 {self.json_path}。 {e}")
            return None

    def _sanitize_name(self, name: str) -> str:
        """将标题转换为安全的文件或目录名。"""
        return "".join(c for c in name if c.isalnum() or c in (' ', '.', '_', '-')).rstrip().replace(' ', '_')

    def _generate_sidebar_html(self, data: Dict[str, Any], current_path_parts: List[str]) -> str:
        """
        递归生成侧边栏的 HTML <ul> 列表。
        非叶子节点（目录）将显示为加粗的文本，叶子节点（页面）将是可点击的链接。

        Args:
            data: 当前处理的目录结构（字典）
            current_path_parts: 当前 HTML 页面相对于输出根目录的路径部分列表
            
        Returns:
            侧边栏的 HTML 字符串
        """
        depth = len(current_path_parts)
        path_to_root = '../' * (depth - 1) if depth > 0 else './'
        if path_to_root == './': # 修正根目录下的路径
            css_relative_path_base = ''
        else:
            css_relative_path_base = path_to_root[:-1]

        def build_list(sub_data: Dict[str, Any], path_prefix_parts: List[str]) -> str:
            html = "<ul>\n"
            for key, value in sub_data.items():
                sanitized_key = self._sanitize_name(key)
                item_path_parts = path_prefix_parts + [sanitized_key]
                
                if isinstance(value, dict):
                    html += f'<li><strong>{key}</strong>\n'
                    html += build_list(value, item_path_parts)
                    html += '</li>\n'
                else:
                    href_parts = [css_relative_path_base] + item_path_parts
                    href = "/".join(href_parts) + ".html"
                    href = href.lstrip('/')

                    html += f'<li><a href="{href}">{key}</a></li>\n'
            html += "</ul>\n"
            return html

        return build_list(data, [])

    def _generate_pages_recursively(self, data: Dict[str, Any], current_path_parts: List[str]):
        """
        递归遍历数据，生成对应的 HTML 文件和目录。

        Args:
            data: 当前处理的目录结构（字典或字符串）
            current_path_parts: 当前在输出目录中的路径部分列表
        """
        for key, value in data.items():
            sanitized_key = self._sanitize_name(key)
            new_path_parts = current_path_parts + [sanitized_key]

            if isinstance(value, dict):
                self._generate_pages_recursively(value, new_path_parts)
            else:
                new_path_parts[-1] += '.html'
                page_path = self.output_dir.joinpath(*new_path_parts)
                page_path.parent.mkdir(parents=True, exist_ok=True)
                
                sidebar_html = self._generate_sidebar_html(self.structure_data, new_path_parts)

                depth = len(new_path_parts)
                css_relative_path = ('../' * (depth - 1)) + self.css_path.name
                
                # 检查 `value` 是否为列表，如果是，则将其合并为单个字符串
                page_content = value
                if isinstance(value, list):
                    page_content = "\n".join(str(item) for item in value)

                # 使用 markdown 库将内容字符串转换为 HTML
                html_from_markdown = markdown.markdown(str(page_content), extensions=['fenced_code', 'tables'])
                
                content_html = self.html_template.format(
                    title=key,
                    css_path=css_relative_path,
                    sidebar_html=sidebar_html,
                    content=html_from_markdown
                )

                with open(page_path, 'w', encoding='utf-8') as f:
                    f.write(content_html)
                print(f"已生成页面: {page_path}")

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

    def generate(self) -> bool:
        """
        执行整个 HTML book 的生成过程。
        
        Returns:
            生成是否成功
        """
        if not self.structure_data:
            print("因 JSON 数据加载失败，已停止生成。")
            return False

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
        return True

    def get_generated_filenames(self) -> List[str]:
        """
        获取生成的所有HTML文件名（不含扩展名）
        
        Returns:
            HTML文件名列表
        """
        if not self.structure_data:
            return []
        
        filenames = []
        self._collect_filenames_recursively(self.structure_data, filenames)
        return filenames
    
    def _collect_filenames_recursively(self, data: Dict[str, Any], filenames: List[str]):
        """递归收集所有文件名"""
        for key, value in data.items():
            if isinstance(value, dict):
                self._collect_filenames_recursively(value, filenames)
            else:
                # 移除.md扩展名
                if key.endswith('.md'):
                    name_without_ext = key[:-3]
                    filenames.append(name_without_ext)


def main():
    """主函数，用于命令行调用"""
    JSON_FILE = "file_structure1.json"
    CSS_FILE = "styles.css"
    OUTPUT_FOLDER = "output"

    try:
        import markdown
    except ImportError:
        print("错误：缺少 'markdown' 库。")
        print("请运行 'pip install markdown' 来安装它。")
        return

    if not os.path.exists(JSON_FILE) or not os.path.exists(CSS_FILE):
        print(f"错误：请确保 {JSON_FILE} 和 {CSS_FILE} 文件与此脚本在同一目录下。")
    else:
        generator = HtmlBookGenerator(
            json_path=JSON_FILE,
            output_dir=OUTPUT_FOLDER,
            css_path=CSS_FILE
        )
        generator.generate()


if __name__ == '__main__':
    main()
