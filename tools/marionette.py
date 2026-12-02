import socket, json, time, base64, sys
class M:
    def __init__(s, port=2828):
        s.sock=socket.create_connection(('127.0.0.1',port),timeout=60); s.id=0; s._read()
        s.cmd('WebDriver:NewSession',{'capabilities':{}})
    def _read(s):
        buf=b''
        while b':' not in buf: buf+=s.sock.recv(1)
        n,rest=buf.split(b':',1); n=int(n)
        while len(rest)<n: rest+=s.sock.recv(n-len(rest))
        return json.loads(rest.decode())
    def cmd(s,name,params=None):
        s.id+=1; msg=json.dumps([0,s.id,name,params or {}]).encode()
        s.sock.sendall(str(len(msg)).encode()+b':'+msg)
        while True:
            r=s._read()
            if isinstance(r,list) and r[1]==s.id:
                if r[2]: raise RuntimeError(r[2])
                return r[3]
    def get(s,url): return s.cmd('WebDriver:Navigate',{'url':url})
    def js(s,script,args=None): return s.cmd('WebDriver:ExecuteScript',{'script':script,'args':args or []})['value']
    def ajs(s,script,args=None): return s.cmd('WebDriver:ExecuteAsyncScript',{'script':script,'args':args or [],'scriptTimeout':120000})['value']
    def size(s,w,h): return s.cmd('WebDriver:SetWindowRect',{'width':w,'height':h})
    def shot(s,path):
        r=s.cmd('WebDriver:TakeScreenshot',{}); open(path,'wb').write(base64.b64decode(r['value']))
