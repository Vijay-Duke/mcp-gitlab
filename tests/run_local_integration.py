"""Run the integration suite through the real SDK against a loopback-only GitLab fixture."""

import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlsplit

PROJECT = {"id": 42, "name": "example", "path": "example", "path_with_namespace": "group/example"}
ROUTES = {
    "/api/v4/user": {"id": 100, "username": "test", "name": "Example"},
    "/api/v4/projects": [PROJECT],
    "/api/v4/projects/42": PROJECT,
    "/api/v4/projects/42/issues": [{"id": 1, "iid": 1, "title": "Issue"}],
    "/api/v4/projects/42/merge_requests": [{"id": 2, "iid": 2, "title": "Review"}],
    "/api/v4/projects/42/repository/branches": [{"name": "main"}],
}


class GitLabHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("PRIVATE-TOKEN") != "local-placeholder":
            self.send_error(401)
            return
        path = urlsplit(self.path).path
        if path not in ROUTES:
            self.send_error(404)
            return
        payload = json.dumps(ROUTES[path]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def main() -> int:
    with ThreadingHTTPServer(("127.0.0.1", 0), GitLabHandler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            env = {
                **os.environ,
                "NO_PROXY": "127.0.0.1",
                "PYTHON_DOTENV_DISABLED": "1",
                "GITLAB_URL": f"http://127.0.0.1:{server.server_port}",
                "GITLAB_PRIVATE_TOKEN": "local-placeholder",
                "GITLAB_TEST_PROJECT_ID": str(PROJECT["id"]),
                "GITLAB_OAUTH_TOKEN": "",
            }
            return subprocess.run(
                [sys.executable, "-m", "pytest", "tests/test_integration.py", "-m", "integration"],
                env=env,
                check=False,
            ).returncode
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    sys.exit(main())
