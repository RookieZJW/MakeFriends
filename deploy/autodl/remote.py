"""AutoDL 远程执行助手（基于 paramiko，支持密码登录）。

用法：
  python remote.py exec "nvidia-smi"
  python remote.py upload 本地文件 /root/目标路径
  python remote.py upload_dir 本地目录 /root/目标目录
连接信息通过环境变量传入：AD_HOST / AD_PORT / AD_USER / AD_PASSWORD
"""
import os
import stat
import sys

import paramiko


def connect():
    host = os.environ["AD_HOST"]
    port = int(os.environ.get("AD_PORT", "22"))
    user = os.environ.get("AD_USER", "root")
    password = os.environ["AD_PASSWORD"]
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(host, port=port, username=user, password=password,
                   timeout=30, banner_timeout=30, auth_timeout=30)
    return client


def run(client, command, timeout=1800):
    chan = client.get_transport().open_session()
    chan.settimeout(timeout)
    chan.exec_command(command)
    out, err = [], []
    while True:
        if chan.recv_ready():
            out.append(chan.recv(65536).decode("utf-8", "ignore"))
        if chan.recv_stderr_ready():
            err.append(chan.recv_stderr(65536).decode("utf-8", "ignore"))
        if chan.exit_status_ready() and not chan.recv_ready() and not chan.recv_stderr_ready():
            break
    code = chan.recv_exit_status()
    sys.stdout.write("".join(out))
    if err:
        sys.stderr.write("".join(err))
    return code


def upload(client, local, remote):
    sftp = client.open_sftp()
    parent = os.path.dirname(remote)
    if parent:
        try:
            sftp.stat(parent)
        except IOError:
            run(client, f"mkdir -p {parent}")
    sftp.put(local, remote)
    sftp.close()
    print(f"uploaded {local} -> {remote}")


def upload_dir(client, local_dir, remote_dir):
    sftp = client.open_sftp()
    run(client, f"mkdir -p {remote_dir}")
    for name in os.listdir(local_dir):
        src = os.path.join(local_dir, name)
        if not os.path.isfile(src):
            continue
        sftp.put(src, f"{remote_dir}/{name}")
        mode = os.stat(src).st_mode
        if mode & stat.S_IXUSR:
            sftp.chmod(f"{remote_dir}/{name}", 0o755)
        print(f"uploaded {name}")
    sftp.close()


def download(client, remote, local):
    sftp = client.open_sftp()
    sftp.get(remote, local)
    sftp.close()
    print(f"downloaded {remote} -> {local}")


if __name__ == "__main__":
    cli = connect()
    try:
        action = sys.argv[1]
        if action == "exec":
            sys.exit(run(cli, sys.argv[2]))
        elif action == "upload":
            upload(cli, sys.argv[2], sys.argv[3])
        elif action == "upload_dir":
            upload_dir(cli, sys.argv[2], sys.argv[3])
        elif action == "download":
            download(cli, sys.argv[2], sys.argv[3])
        else:
            raise SystemExit(f"unknown action {action}")
    finally:
        cli.close()
