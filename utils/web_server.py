"""
Web服务器模块
提供Flask Web服务器来托管生成的HTML书籍
"""

import os
from pathlib import Path
from flask import Flask, send_from_directory
from typing import Optional


class WebServer:
    """Web服务器类，用于托管生成的HTML书籍"""
    
    def __init__(self, output_dir: str = "output", host: str = "127.0.0.1", port: int = 8000):
        """
        初始化Web服务器
        
        Args:
            output_dir: 输出目录路径
            host: 服务器主机地址
            port: 服务器端口
        """
        self.output_dir = Path(output_dir).resolve()
        self.host = host
        self.port = port
        self.app = None
        self._create_app()
    
    def _create_app(self) -> Flask:
        """创建Flask应用"""
        app = Flask(__name__, static_folder=None)

        @app.route('/')
        def root_index():
            return send_from_directory(self.output_dir, 'index.html')

        @app.route('/styles.css')
        def styles():
            return send_from_directory(self.output_dir, 'styles.css')

        @app.route('/script.js')
        def script():
            return send_from_directory(self.output_dir, 'script.js')

        @app.route('/<path:subpath>')
        def serve_page(subpath: str):
            # Serve nested HTML files and assets under output
            # If subpath is a directory, default to its own html file if exists
            requested = self.output_dir / subpath
            print(f"Requested: {requested}")
            if requested.is_dir():
                candidate = requested / (requested.name + '.html')
                if candidate.exists():
                    return send_from_directory(candidate.parent, candidate.name)
            # Otherwise, try to send the file directly (html or asset)
            parent = requested.parent
            print(f"Parent: {parent}, Name: {requested.name}")
            return send_from_directory(parent, requested.name)

        self.app = app
        return app

    def start_server(self, debug: bool = False) -> None:
        """
        启动Web服务器
        
        Args:
            debug: 是否开启调试模式
        """
        if not self.app:
            self._create_app()
        
        print(f"Starting web server at http://{self.host}:{self.port}")
        print(f"Serving files from: {self.output_dir}")
        print("Press Ctrl+C to stop the server")
        
        try:
            self.app.run(host=self.host, port=self.port, debug=debug)
        except KeyboardInterrupt:
            print("\nServer stopped by user")
        except Exception as e:
            print(f"Server error: {e}")

    def check_output_dir(self) -> bool:
        """
        检查输出目录是否存在且包含必要文件
        
        Returns:
            目录是否有效
        """
        if not self.output_dir.exists():
            print(f"Error: Output directory {self.output_dir} does not exist")
            return False
        
        index_file = self.output_dir / "index.html"
        if not index_file.exists():
            print(f"Warning: Index file {index_file} not found")
        
        return True

    def get_server_url(self) -> str:
        """
        获取服务器URL
        
        Returns:
            服务器URL
        """
        return f"http://{self.host}:{self.port}"


def create_web_server(output_dir: str = "output", host: str = "127.0.0.1", port: int = 8000) -> WebServer:
    """
    创建Web服务器实例的便捷函数
    
    Args:
        output_dir: 输出目录路径
        host: 服务器主机地址
        port: 服务器端口
        
    Returns:
        WebServer实例
    """
    return WebServer(output_dir, host, port)


def main():
    """主函数，用于命令行调用"""
    output_dir = os.environ.get('OUTPUT_DIR', 'output')
    host = os.environ.get('HOST', '127.0.0.1')
    port = int(os.environ.get('PORT', '8000'))
    
    server = create_web_server(output_dir, host, port)
    
    if server.check_output_dir():
        server.start_server()
    else:
        print("Cannot start server due to missing output directory")


if __name__ == '__main__':
    main()
