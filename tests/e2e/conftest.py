import os
import shutil
import socket
import threading

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from werkzeug.serving import make_server

from app import create_app
from app.extensions import db


def _find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _create_headless_driver():
    chrome_candidates = [
        shutil.which("google-chrome"),
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    if any(path and os.path.exists(path) for path in chrome_candidates):
        options = ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        return webdriver.Chrome(options=options)

    edge_candidates = [
        shutil.which("msedge"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    if any(path and os.path.exists(path) for path in edge_candidates):
        options = EdgeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        return webdriver.Edge(options=options)

    pytest.skip("Neither Chrome nor Edge browser is installed for Selenium E2E tests")


@pytest.fixture()
def live_server(tmp_path):
    """Run a real Flask HTTP server in a background thread with an isolated SQLite DB."""
    db_path = tmp_path / "e2e_test.db"
    test_app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_path}",
        }
    )

    port = _find_free_port()
    server = make_server("127.0.0.1", port, test_app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield f"http://127.0.0.1:{port}", test_app

    server.shutdown()
    server.server_close()
    thread.join(timeout=5)
    with test_app.app_context():
        db.session.remove()
        db.engine.dispose()


@pytest.fixture()
def driver():
    browser = _create_headless_driver()
    browser.implicitly_wait(5)
    yield browser
    browser.quit()
