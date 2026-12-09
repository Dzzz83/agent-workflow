"""Query Codex hook discovery without starting a model or creating a chat."""

import json
import subprocess
import sys


def hooks_status(binary, cwd):
    with subprocess.Popen([binary, "app-server", "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as process:
        def send(value):
            process.stdin.write(json.dumps(value) + "\n")
            process.stdin.flush()

        def response(identifier):
            for line in process.stdout:
                message = json.loads(line)
                if message.get("id") == identifier:
                    if "error" in message:
                        raise RuntimeError(message["error"])
                    return message["result"]
            raise RuntimeError("Codex app server closed without a response")

        try:
            send({"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "pytest-filter-status", "version": "1.0"}, "capabilities": {"experimentalApi": True}}})
            response(1)
            send({"method": "initialized", "params": {}})
            send({"id": 2, "method": "hooks/list", "params": {"cwds": [cwd]}})
            return response(2)
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == "__main__":
    print(json.dumps(hooks_status(sys.argv[1], sys.argv[2]), indent=2))
