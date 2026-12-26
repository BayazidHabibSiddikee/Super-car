"""Single simulated rover. No actuator interface. Run behind HTTPS for remote access."""
import json
import os
import secrets
from heapq import heappop, heappush
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

token = os.environ["AQUA_TOKEN"]
if len(token) < 32:
    raise SystemExit("Set a random AQUA_TOKEN of at least 32 characters")
position = (2, 6)
goal = None
blocks = {(8, y) for y in range(2, 12)} | {(15, y) for y in range(9)}

def route(start, end):
    frontier = [(0, 0, start)]
    cost = {start: 0}
    parent = {}
    while frontier:
        _, g, p = heappop(frontier)
        if g != cost[p]:
            continue
        if p == end:
            path = []
            while p != start:
                path.append(p)
                p = parent[p]
            return path[::-1]
        x, y = p
        for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            a, b = q
            if not (0 <= a < 22 and 0 <= b < 13) or q in blocks:
                continue
            if g+1 < cost.get(q, float("inf")):
                cost[q] = g+1
                parent[q] = p
                h = abs(end[0]-a) + abs(end[1]-b)
                heappush(frontier, (g+1+h, g+1, q))
    return []

class Dashboard(BaseHTTPRequestHandler):
    def reply(self, kind, data):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path != "/":
            return self.send_error(404)
        self.reply("text/html; charset=utf-8", Path(__file__).with_name("pilot.html").read_bytes())

    def do_POST(self):
        global position, goal
        if self.path != "/pilot" or not secrets.compare_digest(
            self.headers.get("Authorization","").encode(), ("Bearer "+token).encode()
        ):
            return self.send_error(403)
        try:
            n = int(self.headers.get("Content-Length","0"))
            if not 0 < n <= 512:
                raise ValueError
            d = json.loads(self.rfile.read(n))
            op = d["op"]
            if op in ("goal","block"):
                x, y = d["point"]
                if type(x) != int or type(y) != int or not (0 <= x < 22 and 0 <= y < 13):
                    raise ValueError
                if op == "goal" and (x,y) not in blocks:
                    goal = (x,y)
                elif op == "block" and (x,y) not in (position,goal):
                    blocks.symmetric_difference_update({(x,y)})
                else:
                    raise ValueError
            elif op == "stop":
                goal = None
            elif op not in ("read","tick"):
                raise ValueError
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        path = route(position, goal) if goal else []
        if op == "tick" and path:
            position = path.pop(0)
        status = "Idle" if not goal else "Arrived" if goal == position else "Following route" if path else "Blocked"
        self.reply("application/json", json.dumps(dict(position=position, goal=goal,
                   blocks=sorted(blocks), path=path, status=status)).encode())

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8787), Dashboard).serve_forever()
