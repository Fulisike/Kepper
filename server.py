import os
from pathlib import Path
from flask import Flask, send_from_directory


OUTPUT_DIR = Path('output').resolve()


def create_app() -> Flask:
    app = Flask(__name__, static_folder=None)

    @app.route('/')
    def root_index():
        return send_from_directory(OUTPUT_DIR, 'index.html')

    @app.route('/styles.css')
    def styles():
        return send_from_directory(OUTPUT_DIR, 'styles.css')

    @app.route('/script.js')
    def script():
        return send_from_directory(OUTPUT_DIR, 'script.js')

    @app.route('/<path:subpath>')
    def serve_page(subpath: str):
        # Serve nested HTML files and assets under output
        # If subpath is a directory, default to its own html file if exists
        requested = OUTPUT_DIR / subpath
        print(requested)
        if requested.is_dir():
            candidate = requested / (requested.name + '.html')
            if candidate.exists():
                return send_from_directory(candidate.parent, candidate.name)
        # Otherwise, try to send the file directly (html or asset)
        parent = requested.parent
        print(parent, requested.name)
        return send_from_directory(parent, requested.name)

    return app


if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', '8000'))
    app.run(host='127.0.0.1', port=port, debug=False)


