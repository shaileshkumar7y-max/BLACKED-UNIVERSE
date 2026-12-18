"""BLACKED optional same-origin server. Deploy behind HTTPS; stdlib + SQLite.
Do not expose the development HTTP port to the internet. See BACKEND.md."""
import argparse, getpass, hashlib, hmac, json, os, re, secrets, sqlite3, threading, time
from contextlib import contextmanager
from datetime import datetime, timezone
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, unquote
import mimetypes

ROOT=Path(__file__).resolve().parent
DB=Path(os.getenv("BLACKED_DB",str(Path.home()/".blacked-universe"/"account.sqlite3"))).resolve()
ORIGIN=os.getenv("BLACKED_ORIGIN","http://127.0.0.1:8780").rstrip("/")
DEV=os.getenv("BLACKED_DEV","")=="1"
COOKIE="blacked_session" if DEV else "__Host-blacked_session"
SESSION_AGE=86400*7
ITERATIONS=600000
MAX_BODY=256*1024
CATS={"All","Lace","Everyday","Signature","Modest","Heritage","Art"}
STATUS={"new","reviewing","closed"}
ALLOWED={".html",".css",".js",".webp",".svg",".png",".webmanifest"}
RATE={}
LOCK=threading.Lock()
def utc():return datetime.now(timezone.utc).isoformat()
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def password_hash(p,salt):return hashlib.pbkdf2_hmac("sha256",p.encode(),bytes.fromhex(salt),ITERATIONS).hex()
def valid_password(p):return isinstance(p,str) and 12<=len(p)<=128
def valid_user(u):return isinstance(u,str) and re.fullmatch(r"[a-zA-Z0-9_\-]{3,32}",u) is not None
def blank():return {"profile":{"name":"","collection":"All"},"cart":[],"wishes":[],"briefs":[]}
class APIError(Exception):
 def __init__(self,status,message):self.status,self.message=status,message
def fail(status,msg):raise APIError(status,msg)
@contextmanager
def db():
 c=sqlite3.connect(DB,timeout=10);c.row_factory=sqlite3.Row;c.execute("PRAGMA foreign_keys=ON");c.execute("PRAGMA busy_timeout=10000")
 try:
  yield c;c.commit()
 except Exception:
  c.rollback();raise
 finally:c.close()
def init():
 DB.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
 os.umask(0o077)
 with db() as c:
  c.executescript("""
 CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE COLLATE NOCASE, salt TEXT NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('customer','admin')), created TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL);
 CREATE TABLE IF NOT EXISTS state(user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, revision INTEGER NOT NULL DEFAULT 0, data TEXT NOT NULL);
 """)
def create_user(c,username,password,role='customer'):
 if not valid_user(username) or not valid_password(password):fail(400,"Use a 3–32 character username and password of 12–128 characters.")
 salt=secrets.token_hex(16)
 try:
  cur=c.execute("INSERT INTO users(username,salt,password_hash,role,created) VALUES(?,?,?,?,?)",(username,salt,password_hash(password,salt),role,utc()))
 except sqlite3.IntegrityError:fail(409,"Username is unavailable.")
 uid=cur.lastrowid
 c.execute("INSERT INTO state(user_id,data) VALUES(?,?)",(uid,json.dumps(blank())))
 return c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
def public_user(u):return {"username":u["username"],"role":u["role"]} if u else None
def bounded_string(v,n):return isinstance(v,str) and len(v)<=n
def clean_cart(v):
 if not isinstance(v,list) or len(v)>80:fail(400,"Invalid bag.")
 out=[]
 for x in v:
  if not isinstance(x,dict) or not bounded_string(x.get("id"),80) or not bounded_string(x.get("size"),16):fail(400,"Invalid bag item.")
  out.append({"id":x["id"],"size":x["size"]})
 return out
def clean_state(data):
 if not isinstance(data,dict):fail(400,"Invalid data.")
 p=data.get("profile");w=data.get("wishes");b=data.get("briefs")
 if not isinstance(p,dict) or not bounded_string(p.get("name"),60) or not isinstance(p.get("collection"),str) or p.get("collection") not in CATS:fail(400,"Invalid profile.")
 if not isinstance(w,list) or len(w)>200 or not all(bounded_string(x,80) for x in w):fail(400,"Invalid wishlist.")
 if not isinstance(b,list) or len(b)>30:fail(400,"Invalid briefs.")
 out=[]
 for x in b:
  if not isinstance(x,dict):fail(400,"Invalid brief.")
  item={}
  for k,n in (("title",70),("collection",80),("style",80),("format",80),("ref",100),("prompt",5000)):
   if not bounded_string(x.get(k),n):fail(400,"Invalid brief field.")
   item[k]=x[k]
  if not re.fullmatch(r"[a-zA-Z0-9_-]+\.webp",item["ref"]) or not (ROOT/item["ref"]).is_file():fail(400,"Invalid reference image.")
  out.append(item)
 return {"profile":{"name":p["name"],"collection":p["collection"]},"cart":clean_cart(data.get("cart")),"wishes":list(dict.fromkeys(w)),"briefs":out}
def rate(key,limit,window):
 now=time.monotonic()
 with LOCK:
  expired=[k for k,(_,ts) in RATE.items() if now-ts>window]
  for k in expired:RATE.pop(k,None)
  count,ts=RATE.get(key,(0,now))
  if count>=limit:fail(429,"Too many requests. Please wait and try again.")
  RATE[key]=(count+1,ts)
class Handler(BaseHTTPRequestHandler):
 server_version="BLACKED-UNIVERSE"
 def log_message(self,*args):pass # Never log request paths, auth or user data.
 def security(self):
  self.send_header("X-Content-Type-Options","nosniff");self.send_header("Referrer-Policy","same-origin")
  self.send_header("X-Frame-Options","DENY")
  self.send_header("Permissions-Policy","camera=(), microphone=(), geolocation=()")
  self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'")
 def reply(self,status,data,cookie=None):
  payload=json.dumps(data,ensure_ascii=False).encode();self.send_response(status);self.security();self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Cache-Control","no-store")
  if cookie:self.send_header("Set-Cookie",cookie)
  self.send_header("Content-Length",str(len(payload)));self.end_headers();self.wfile.write(payload)
 def input(self):
  if self.headers.get("Origin")!=ORIGIN:fail(403,"Origin rejected.")
  if self.headers.get("Content-Type","").split(";")[0]!="application/json":fail(415,"JSON required.")
  try:n=int(self.headers.get("Content-Length","0"))
  except ValueError:fail(400,"Invalid request.")
  if n<=0 or n>MAX_BODY:fail(413,"Invalid request size.")
  try:v=json.loads(self.rfile.read(n))
  except (ValueError,UnicodeDecodeError):fail(400,"Malformed JSON.")
  if not isinstance(v,dict):fail(400,"Object required.")
  return v
 def token(self):
  try:
   cookies=SimpleCookie(self.headers.get("Cookie",""));m=cookies.get(COOKIE);return m.value if m else ""
  except Exception:return ""
 def user(self,c):
  t=self.token()
  if not t:return None
  return c.execute("SELECT u.* FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token=? AND s.expires>?",(digest(t),int(time.time()))).fetchone()
 def require(self,c,admin=False):
  u=self.user(c)
  if not u:fail(401,"Sign in required.")
  if admin and u["role"]!="admin":fail(403,"Administrator permission required.")
  return u
 def cookie(self,t,age):return f"{COOKIE}={t}; Path=/; Max-Age={age}; HttpOnly; SameSite=Strict"+("" if DEV else "; Secure")
 def new_session(self,c,u):
  if self.token():c.execute("DELETE FROM sessions WHERE token=?",(digest(self.token()),))
  c.execute("DELETE FROM sessions WHERE expires<=?",(int(time.time()),))
  t=secrets.token_urlsafe(32);c.execute("INSERT INTO sessions VALUES(?,?,?)",(digest(t),u["id"],int(time.time())+SESSION_AGE));return self.cookie(t,SESSION_AGE)
 def route(self,method,path):
  data=self.input() if method!="GET" else None
  with db() as c:
   if method=="GET" and path=="session":return 200,{"user":public_user(self.user(c))},None
   if method=="POST" and path in ("login","register"):
    rate(("auth",self.client_address[0]),15,900);name=data.get("username");pw=data.get("password")
    if not valid_user(name) or not valid_password(pw):fail(400,"Invalid username or password format.")
    if path=="register":
     u=create_user(c,name,pw)
    else:
     u=c.execute("SELECT * FROM users WHERE username=?",(name,)).fetchone()
     computed=password_hash(pw,u["salt"] if u else "00"*16)
     if not u or not hmac.compare_digest(computed,u["password_hash"]):fail(401,"Invalid username or password.")
    return 200,{"user":public_user(u)},self.new_session(c,u)
   if method=="POST" and path=="logout":
    c.execute("DELETE FROM sessions WHERE token=?",(digest(self.token()),));return 200,{"ok":True},self.cookie("",0)
   if path=="state" and method in ("GET","PUT"):
    u=self.require(c);row=c.execute("SELECT revision,data FROM state WHERE user_id=?",(u["id"],)).fetchone()
    if method=="GET":return 200,{"revision":row["revision"],"data":json.loads(row["data"])},None
    d=clean_state(data.get("data"));rev=data.get("revision")
    if type(rev) is not int:fail(400,"Invalid revision.")
    cur=c.execute("UPDATE state SET data=?,revision=revision+1 WHERE user_id=? AND revision=?",(json.dumps(d),u["id"],rev))
    if not cur.rowcount:fail(409,"Account data changed. Restore the latest version before saving again.")
    return 200,{"revision":rev+1},None
   if path=="account" and method=="DELETE":
    u=self.require(c);pw=data.get("password");rate(("delete",u["id"]),8,900)
    if not valid_password(pw) or not hmac.compare_digest(password_hash(pw,u["salt"]),u["password_hash"]):fail(403,"Password confirmation failed.")
    c.execute("DELETE FROM users WHERE id=?",(u["id"],));return 200,{"ok":True},self.cookie("",0)
   fail(404,"API route not found.")
 def handle_method(self,method):
  try:
   path=unquote(urlsplit(self.path).path)
   if path.startswith("/api/"):
    status,data,cookie=self.route(method,path[5:]);self.reply(status,data,cookie);return
   if method!="GET":fail(405,"Method not allowed.")
   name=path.lstrip("/") or "index.html"
   # Only known flat static file extensions are exposed. Never serve DB, sources, configs or docs.
   if "/" in name or "\\" in name or name.startswith(".") or Path(name).suffix not in ALLOWED:fail(404,"Not found.")
   target=ROOT/name
   if not target.is_file() or target.is_symlink():fail(404,"Not found.")
   payload=target.read_bytes();mime=mimetypes.guess_type(name)[0] or "application/octet-stream"
   if name.endswith(".webmanifest"):mime="application/manifest+json"
   self.send_response(200);self.security();self.send_header("Content-Type",mime);self.send_header("Cache-Control","no-cache");self.send_header("Content-Length",str(len(payload)));self.end_headers();self.wfile.write(payload)
  except APIError as ex:self.reply(ex.status,{"error":ex.message})
  except (BrokenPipeError,ConnectionResetError):pass
  except Exception:self.reply(500,{"error":"Server error. Try again later."})
 def do_GET(self):self.handle_method("GET")
 def do_POST(self):self.handle_method("POST")
 def do_PUT(self):self.handle_method("PUT")
 def do_DELETE(self):self.handle_method("DELETE")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--port",type=int,default=8780);ap.add_argument("--admin",help="Create an administrator username using a hidden password prompt");args=ap.parse_args();init()
 if args.admin:
  pw=getpass.getpass("New admin password: ")
  if pw!=getpass.getpass("Confirm: "):raise SystemExit("Passwords do not match.")
  with db() as c:create_user(c,args.admin,pw,"admin")
  print("Administrator created.");return
 if not DEV and not ORIGIN.startswith("https://"):raise SystemExit("Production mode requires BLACKED_ORIGIN=https://your-domain. Use HTTPS reverse proxy.")
 if DEV and not re.fullmatch(r"http://(?:127\.0\.0\.1|localhost):\d+",ORIGIN):raise SystemExit("Dev mode only supports loopback.")
 server=ThreadingHTTPServer(("127.0.0.1",args.port),Handler);print(f"BLACKED backend listening on loopback port {args.port}.",flush=True);server.serve_forever()
if __name__=="__main__":main()
