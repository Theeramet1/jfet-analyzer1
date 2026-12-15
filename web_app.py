"""Entry point for launching the N-channel JFET Analyzer Web UI."""

from src.web_server import serve_web_app


if __name__ == "__main__":
    serve_web_app(host="127.0.0.1", port=8000)
