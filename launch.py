import argparse
import socket
import threading
import time
import webbrowser
import uvicorn

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8840);parser.add_argument('--no-browser',action='store_true');args=parser.parse_args()
    if not args.no_browser:
        def open_ui():
            for _ in range(100):
                try:
                    with socket.create_connection(('127.0.0.1',args.port),timeout=.2): break
                except OSError: time.sleep(.1)
            webbrowser.open(f'http://127.0.0.1:{args.port}')
        threading.Thread(target=open_ui,daemon=True).start()
    uvicorn.run('app.server:app',host='127.0.0.1',port=args.port,log_level='info',access_log=False)

if __name__=='__main__':main()
