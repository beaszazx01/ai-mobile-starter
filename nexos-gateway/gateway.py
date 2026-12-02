import os,json,time,secrets,hmac
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer

CFG=os.path.expanduser("~/.config/nexus")
TOKEN=os.path.join(CFG,"gateway.token")
QUEUE=os.path.join(CFG,"inbox.jsonl")
HOST="127.0.0.1"
PORT=8765

if not os.path.exists(TOKEN):
    with open(TOKEN,"w") as f:
        f.write(secrets.token_urlsafe(32))
    os.chmod(TOKEN,0o600)

class Handler(BaseHTTPRequestHandler):
    def reply(self,code,data):
        b=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self,*a):
        pass

    def do_GET(self):
        if self.path=="/health":
            return self.reply(200,{"service":"NEXUS Gateway","status":"ready"})
        self.reply(404,{"error":"not found"})

    def do_POST(self):
        if self.path!="/task":
            return self.reply(404,{"error":"not found"})
        expected=open(TOKEN).read().strip()
        supplied=self.headers.get("Authorization","").removeprefix("Bearer ").strip()
        if not hmac.compare_digest(expected,supplied):
            return self.reply(401,{"error":"unauthorized"})
        try:
            size=int(self.headers.get("Content-Length","0"))
            if size<1 or size>65536:
                return self.reply(413,{"error":"invalid size"})
            data=json.loads(self.rfile.read(size))
            task=data.get("task","").strip()
            if not isinstance(task,str) or not task or len(task)>10000:
                return self.reply(400,{"error":"task must be 1-10000 characters"})
            item={"id":secrets.token_hex(8),"time":int(time.time()),"task":task,"status":"queued"}
            with open(QUEUE,"a") as f:
                f.write(json.dumps(item,ensure_ascii=False)+"\n")
            os.chmod(QUEUE,0o600)
            self.reply(202,{"accepted":True,"id":item["id"],"status":"queued"})
        except Exception:
            self.reply(400,{"error":"invalid request"})

ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
