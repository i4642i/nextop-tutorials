"""A local door to the model server, one per run: every framework talks to it as to an OpenAI-compatible server.
It puts the same model in every request, takes out the settings a framework adds (temperature and the like), and
counts requests, tokens and time. The server's address and key stay in this process."""
import http.server
import json
import os
import threading
import time
import urllib.error
import urllib.request

KEEP = ("messages", "tools", "tool_choice", "parallel_tool_calls", "stream", "stream_options", "response_format",
        "stop")


class Proxy:
    def __init__(self, keep_bodies: bool = False, settings: tuple = (), add: dict | None = None, port: int = 0):
        self.model, self.keep, self.requests = os.environ["MODEL_NAME"], keep_bodies, []
        self.passed = KEEP + tuple(settings)            # settings: extra ones that may go through
        self.add = dict(add or {})                      # put into every request, the same for every framework
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def head(self, code, kind="application/json"):
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.end_headers()

            def do_GET(self):
                self.head(200)
                self.wfile.write(json.dumps({"object": "list", "data": [{"id": outer.model, "object": "model"}]}).encode())

            def do_POST(self):
                outer.forward(self, json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}/v1"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def forward(self, to, sent: dict) -> None:
        body = {"model": self.model, **{k: sent[k] for k in self.passed if k in sent and sent[k] is not None}, **self.add}
        if body.get("stream"):
            body["stream_options"] = {"include_usage": True}
        row = {"start": time.time(), "removed": sorted(set(sent) - set(self.passed) - {"model"}),
               "stream": bool(body.get("stream"))}
        if self.keep:
            row["body"] = body
        self.requests.append(row)
        req = urllib.request.Request(os.environ["MODEL_BASE_URL"].rstrip("/") + "/chat/completions",
                                     json.dumps(body).encode(),
                                     {"Content-Type": "application/json",
                                      "Authorization": "Bearer " + os.environ["MODEL_API_KEY"]})
        try:
            with urllib.request.urlopen(req, timeout=400) as r:
                to.head(200, r.headers.get("Content-Type", "application/json"))
                got = b""
                while piece := (r.readline() if row["stream"] else r.read()):
                    got += piece
                    to.wfile.write(piece)
                    to.wfile.flush()
            row["status"] = 200
            self._usage(row, got)
        except urllib.error.HTTPError as e:
            row["status"], row["error"] = e.code, e.read().decode("utf-8", "replace")[:500]
            to.head(e.code)
            to.wfile.write(json.dumps({"error": {"message": "the model server refused the request"}}).encode())
        except OSError as e:
            row["status"], row["error"] = 0, type(e).__name__
        finally:
            row["seconds"] = round(time.time() - row["start"], 3)

    def _usage(self, row: dict, got: bytes) -> None:
        use: dict = {}
        if row["stream"]:
            for line in got.decode("utf-8", "replace").splitlines():
                if line.startswith("data:") and "[DONE]" not in line:
                    use = json.loads(line[5:]).get("usage") or use
        else:
            data = json.loads(got)
            use = data.get("usage") or {}
            if self.keep:
                row["reply"] = data["choices"][0]["message"]
        row.update(tokens_in=use.get("prompt_tokens") or 0, tokens_out=use.get("completion_tokens") or 0)

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def totals(self) -> dict:
        rs = self.requests
        return {"calls": len(rs), "refused": sum(r.get("status") != 200 for r in rs),
                "tokens_in": sum(r.get("tokens_in", 0) for r in rs),
                "tokens_out": sum(r.get("tokens_out", 0) for r in rs),
                "first_tokens_in": rs[0].get("tokens_in", 0) if rs else 0, "model_seconds": round(covered(rs), 3)}


def covered(rows: list[dict]) -> float:
    """Seconds in which at least one request was open."""
    total, end = 0.0, 0.0
    for a, b in sorted((r["start"], r["start"] + r.get("seconds", 0)) for r in rows):
        total += max(0.0, b - max(a, end))
        end = max(end, b)
    return total


if __name__ == "__main__":                              # python -m nextop_bench.door <port>: a door in its own process
    import sys

    from nextop_bench import settings
    d = Proxy(add=settings.extra(), port=int(sys.argv[1]))
    print(d.url, flush=True)
    threading.Event().wait()
