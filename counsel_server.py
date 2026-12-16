from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from urllib.request import Request, urlopen


BASE = os.path.dirname(os.path.abspath(__file__))
PROFILE = os.path.join(BASE, "student_profile.json")
HISTORY = os.path.join(BASE, "counsel_history.json")
DEFAULT_PROFILE = {
    "name": "홍길동",
    "goal": "인공지능학과",
    "interests": ["바이브코딩", "에이전트"],
    "activities": [],
}


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save_json(path, value):
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, indent=2)
    os.replace(temp, path)


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def request_json(self):
        size = int(self.headers.get("Content-Length", "0"))
        return json.loads(self.rfile.read(size).decode("utf-8"))

    def do_GET(self):
        if self.path == "/":
            try:
                with open(os.path.join(BASE, "counsel_bot.html"), "rb") as file:
                    body = file.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except FileNotFoundError:
                self.respond(404, {"error": "counsel_bot.html을 찾을 수 없습니다."})
            return

        try:
            if self.path == "/api/profile":
                profile = load_json(PROFILE, DEFAULT_PROFILE)
                if not os.path.exists(PROFILE):
                    save_json(PROFILE, profile)
                self.respond(200, profile)
            elif self.path == "/api/history":
                self.respond(200, load_json(HISTORY, []))
            else:
                self.respond(404, {"error": "요청한 경로를 찾을 수 없습니다."})
        except (OSError, json.JSONDecodeError, UnicodeDecodeError) as error:
            self.respond(500, {"error": str(error)})

    def do_POST(self):
        try:
            data = self.request_json()
            if self.path == "/api/profile":
                save_json(PROFILE, data)
                self.respond(200, {"saved": True})
                return
            if self.path != "/api/counsel":
                self.respond(404, {"error": "요청한 경로를 찾을 수 없습니다."})
                return

            question = data.get("question", "").strip()
            if not question:
                self.respond(400, {"error": "question을 입력해주세요."})
                return

            profile = load_json(PROFILE, DEFAULT_PROFILE)
            prompt = (
                "학생 프로필을 참고해 진로 상담을 한국어로 답하세요.\n"
                f"프로필: {json.dumps(profile, ensure_ascii=False)}\n"
                f"질문: {question}"
            )
            payload = json.dumps({
                "model": "qwen3.5:4b",
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            }).encode()
            request = Request(
                "http://localhost:11434/api/chat",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(request, timeout=180) as response:
                answer = json.load(response)["message"]["content"]

            history = load_json(HISTORY, [])
            stamp = HISTORY + ".stamp"
            open(stamp, "w").close()
            history.append({
                "time": os.path.getmtime(stamp),
                "question": question,
                "answer": answer,
            })
            os.remove(stamp)
            save_json(HISTORY, history)
            self.respond(200, {"answer": answer})
        except (json.JSONDecodeError, UnicodeDecodeError, OSError, KeyError) as error:
            status = 400 if isinstance(error, json.JSONDecodeError) else 500
            self.respond(status, {"error": str(error)})


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
