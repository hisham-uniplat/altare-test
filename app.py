import os, sqlite3, json, time
from http.server import BaseHTTPRequestHandler, HTTPServer

DB = os.environ.get("DB_PATH", os.path.join(os.getcwd(), "counter.db"))
START = time.time()

def bump():
    con = sqlite3.connect(DB, timeout=10)
    try:
        con.execute("CREATE TABLE IF NOT EXISTS hits(id INTEGER PRIMARY KEY, n INTEGER, ts TEXT)")
        con.execute("INSERT INTO hits(n, ts) VALUES (1, datetime('now'))")
        con.commit()
        n = con.execute("SELECT COUNT(*) FROM hits").fetchone()[0]
    finally:
        con.close()
    return n

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/health"):
            body = json.dumps({"ok": True}).encode()
        else:
            n = bump()
            body = json.dumps({
                "hits": n, "db": DB, "db_exists": os.path.exists(DB),
                "db_size": os.path.getsize(DB) if os.path.exists(DB) else 0,
                "cwd": os.getcwd(), "uptime_s": round(time.time() - START, 1),
                "now": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print("listening on", port, "db", DB, flush=True)
    HTTPServer(("0.0.0.0", port), H).serve_forever()
