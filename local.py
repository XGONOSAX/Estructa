from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from api.chat import handler
class Local(SimpleHTTPRequestHandler):
    def __init__(self,*args):
        super().__init__(*args,directory='public')
    def do_POST(self):
        if self.path=='/api/chat': handler.do_POST(self)
        else: self.send_error(404)
if __name__=='__main__':
    print('http://127.0.0.1:8765')
    ThreadingHTTPServer(('127.0.0.1',8765),Local).serve_forever()
