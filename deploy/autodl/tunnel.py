"""本地端口转发：127.0.0.1:LOCAL -> AutoDL 实例内的 6006 网关（临时联调用）

连接信息从环境变量读取，避免把实例地址和密码写进仓库：
  AD_HOST / AD_PORT / AD_USER / AD_PASSWORD
"""
import os
import select
import socket
import sys
import threading
import paramiko

HOST = os.environ["AD_HOST"]
PORT = int(os.environ.get("AD_PORT", "22"))
USER = os.environ.get("AD_USER", "root")
PASSWORD = os.environ["AD_PASSWORD"]
LOCAL_PORT = 6006
REMOTE = ("127.0.0.1", 6006)


def pipe(a, b):
    try:
        while True:
            r, _, _ = select.select([a, b], [], [], 0.5)
            if a in r:
                data = a.recv(65536)
                if not data:
                    break
                b.sendall(data)
            if b in r:
                data = b.recv(65536)
                if not data:
                    break
                a.sendall(data)
    except Exception:
        pass
    finally:
        try:
            a.close()
        except Exception:
            pass
        try:
            b.close()
        except Exception:
            pass


def main():
    transport = paramiko.Transport((HOST, PORT))
    transport.connect(username=USER, password=PASSWORD)
    transport.set_keepalive(30)
    print("tunnel ready", flush=True)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", LOCAL_PORT))
    server.listen(64)
    print(f"listening 127.0.0.1:{LOCAL_PORT} -> {HOST}:6006", flush=True)

    while True:
        conn, addr = server.accept()
        try:
            chan = transport.open_channel("direct-tcpip", REMOTE, addr)
        except Exception as e:
            print("open_channel failed", e, flush=True)
            conn.close()
            continue
        threading.Thread(target=pipe, args=(conn, chan), daemon=True).start()


if __name__ == "__main__":
    main()
