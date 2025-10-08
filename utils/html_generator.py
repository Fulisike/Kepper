"""
HTML书籍生成器模块（完美整合版）
功能：
1️⃣ 左侧边栏自动高亮并滚动到当前项；
2️⃣ 固定的上一页/下一页按钮（路径无误）。
"""

import json
import os
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
import markdown


class HtmlBookGenerator:
    def __init__(self, json_path: str, output_dir: str = "output", css_path: str = "styles.css"):
        self.json_path = Path(json_path)
        self.output_dir = Path(output_dir)
        self.css_path = Path(css_path)
        self.structure_data = self._load_json()

        # HTML模板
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
    <style>
        /* 顶部导航按钮样式 */
        .page-nav {{
            position: sticky;
            top: 0;
            background: #fff;
            padding: 8px 10px;
            display: flex;
            justify-content: space-between;
            border-bottom: 1px solid #ddd;
            z-index: 20;
        }}
        .page-nav button {{
            padding: 4px 10px;
            border: 1px solid #aaa;
            border-radius: 6px;
            background: #f5f5f5;
            cursor: pointer;
        }}
        .page-nav button:disabled {{
            opacity: 0.5;
            cursor: not-allowed;
        }}
        /* 侧栏激活项样式 */
        .nav-menu a.active {{
            background: #e8f4ff;
            font-weight: 600;
            border-left: 3px solid #0b74de;
            padding-left: 6px;
        }}
    </style>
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
            <div class="page-nav">
                <button id="prev-btn">上一页</button>
                <button id="next-btn">下一页</button>
            </div>

            <h1>{title}</h1>
            <div class="markdown-body">
                {content}
            </div>
        </main>
    </div>

    {sidebar_script}
    {page_nav_script}
</body>
</html>
"""

    # ---------------- JSON 加载 ---------------- #

    def _load_json(self):
        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print("加载 JSON 出错:", e)
            return None

    def _sanitize_name(self, name: str) -> str:
        return "".join(c for c in name if c.isalnum() or c in (' ', '.', '_', '-')).rstrip().replace(' ', '_')

    # ---------------- 生成侧栏 HTML ---------------- #

    def _generate_sidebar_html(self, data: Dict[str, Any], current_path_parts: List[str]) -> str:
        def build_list(sub_data, path_prefix_parts):
            html = "<ul>\n"
            for key, value in sub_data.items():
                sanitized_key = self._sanitize_name(key)
                item_path_parts = path_prefix_parts + [sanitized_key]
                if isinstance(value, dict):
                    html += f"<li><strong>{key}</strong>\n"
                    html += build_list(value, item_path_parts)
                    html += "</li>\n"
                else:
                    href = "/" + "/".join(item_path_parts) + ".html"
                    html += f'<li><a href="{href}">{key}</a></li>\n'
            html += "</ul>\n"
            return html
        return build_list(data, [])

    # ---------------- 功能1：侧栏高亮（完整版） ---------------- #

    def _get_sidebar_highlight_script(self) -> str:
        """返回稳健版侧栏高亮脚本（来自验证通过的版本）"""
        return """
<style>
.nav-menu a.active {
    background: #e8f4ff;
    font-weight: 600;
    border-left: 3px solid #0b74de;
    padding-left: 6px;
}
</style>

<script>
document.addEventListener('DOMContentLoaded', function() {
  try {
    const nav = document.querySelector('.nav-menu');
    if (!nav) return;
    const links = Array.from(nav.querySelectorAll('a'));

    // 当前页面最后一段，如 "page.html"
    const pathParts = location.pathname.split('/').filter(Boolean);
    const currentFile = pathParts.length ? pathParts[pathParts.length - 1] : '';

    let matched = null;
    for (const a of links) {
      const hrefAttr = a.getAttribute('href') || '';
      try {
        // 用 URL 解析相对路径，取 pathname 最后段
        const resolved = new URL(hrefAttr, location.href);
        const aParts = resolved.pathname.split('/').filter(Boolean);
        const aFile = aParts.length ? aParts[aParts.length - 1] : '';
        if (aFile === currentFile) {
          a.classList.add('active');
          if (a.parentElement) a.parentElement.classList.add('active');
          matched = a;
          break;
        }
      } catch (e) {
        // fallback 简单比对
        const rawParts = hrefAttr.split('/').filter(Boolean);
        const rawFile = rawParts.length ? rawParts[rawParts.length - 1] : '';
        if (rawFile && currentFile && rawFile === currentFile) {
          a.classList.add('active');
          matched = a;
          break;
        }
      }
    }

    if (matched) {
      // 找到最近可滚动容器
      let scrollContainer = nav;
      function isScrollable(el) {
        if (!el) return false;
        const style = window.getComputedStyle(el);
        const overflowY = style.getPropertyValue('overflow-y');
        return (el.scrollHeight > el.clientHeight) || overflowY === 'auto' || overflowY === 'scroll';
      }
      let probe = matched.parentElement;
      while (probe && probe !== document.body) {
        if (isScrollable(probe)) { scrollContainer = probe; break; }
        probe = probe.parentElement;
      }
      try {
        matched.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'auto' });
      } catch (e) {
        try {
          const offset = matched.offsetTop - (scrollContainer.clientHeight / 2);
          scrollContainer.scrollTop = Math.max(0, offset);
        } catch (err) {}
      }
    }
  } catch (err) {
    console.error('sidebar highlight error', err);
  }
});
</script>
"""


    # ---------------- 功能2：上一页/下一页 ---------------- #

    def _get_page_nav_script(self, prev_href: Optional[str], next_href: Optional[str]) -> str:
        prev = f"'{prev_href}'" if prev_href else "null"
        next_ = f"'{next_href}'" if next_href else "null"
        return f"""
<script>
document.addEventListener('DOMContentLoaded', function() {{
    const prev = {prev};
    const next = {next_};
    const btnPrev = document.getElementById('prev-btn');
    const btnNext = document.getElementById('next-btn');
    if (prev) {{
        btnPrev.onclick = () => location.href = prev;
    }} else {{
        btnPrev.disabled = true;
    }}
    if (next) {{
        btnNext.onclick = () => location.href = next;
    }} else {{
        btnNext.disabled = true;
    }}
}});
</script>
"""

    # ---------------- 页面顺序列表 ---------------- #

    def _get_all_page_paths(self) -> List[str]:
        paths = []
        def collect(d, prefix=[]):
            for k, v in d.items():
                safe = self._sanitize_name(k)
                if isinstance(v, dict):
                    collect(v, prefix + [safe])
                else:
                    paths.append("/" + "/".join(prefix + [safe]) + ".html")
        collect(self.structure_data)
        return paths

    # ---------------- 页面生成 ---------------- #

    def _generate_pages_recursively(self, data: Dict[str, Any], current_path_parts: List[str]):
        all_pages = self._get_all_page_paths()
        for key, value in data.items():
            sanitized_key = self._sanitize_name(key)
            new_path_parts = current_path_parts + [sanitized_key]

            if isinstance(value, dict):
                self._generate_pages_recursively(value, new_path_parts)
            else:
                new_path_parts[-1] += ".html"
                page_path = self.output_dir.joinpath(*new_path_parts)
                page_path.parent.mkdir(parents=True, exist_ok=True)

                sidebar_html = self._generate_sidebar_html(self.structure_data if self.structure_data else {}, new_path_parts)
                css_relative_path = ("../" * (len(new_path_parts) - 1)) + self.css_path.name

                # 确定上下页
                current_rel = "/" + "/".join(new_path_parts)
                idx = all_pages.index(current_rel)
                prev_href = all_pages[idx - 1] if idx > 0 else None
                next_href = all_pages[idx + 1] if idx < len(all_pages) - 1 else None

                html_md = markdown.markdown(
                    str("\n".join(value) if isinstance(value, list) else value),
                    extensions=["fenced_code", "tables"]
                )

                page_html = self.html_template.format(
                    title=key,
                    css_path=css_relative_path,
                    sidebar_html=sidebar_html,
                    content=html_md,
                    sidebar_script=self._get_sidebar_highlight_script(),
                    page_nav_script=self._get_page_nav_script(prev_href, next_href),
                )

                with open(page_path, "w", encoding="utf-8") as f:
                    f.write(page_html)
                print(f"✅ 生成页面: {page_path}")

    # ---------------- index 跳转 ---------------- #

    def _create_index_redirect(self):
        if not self.structure_data:
            return
        first_item_key = next(iter(self.structure_data))
        first_item_value = self.structure_data[first_item_key]
        target = [self._sanitize_name(first_item_key)]
        cur = first_item_value
        while isinstance(cur, dict):
            k = next(iter(cur))
            target.append(self._sanitize_name(k))
            cur = cur[k]
        redirect_url = "/" + "/".join(target) + ".html"
        index_html = f"""<!DOCTYPE html><html><head>
<meta http-equiv="refresh" content="0; url={redirect_url}" />
</head><body>跳转中... <a href="{redirect_url}">手动跳转</a></body></html>"""
        (self.output_dir / "index.html").write_text(index_html, encoding="utf-8")

    # ---------------- 主生成流程 ---------------- #

    def generate(self) -> bool:
        if not self.structure_data:
            print("❌ JSON 数据加载失败")
            return False
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
        self.output_dir.mkdir(parents=True)
        try:
            shutil.copy(self.css_path, self.output_dir)
        except FileNotFoundError:
            pass
        print("开始生成 HTML 页面...")
        self._generate_pages_recursively(self.structure_data, [])
        self._create_index_redirect()
        print("✅ 全部页面生成完成")
        return True
