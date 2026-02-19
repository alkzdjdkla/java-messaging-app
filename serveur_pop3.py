import socket
import os

HOST = "127.0.0.1"
PORT = 1100

MAILS_DIR = "mails"

# Choisis ici la boîte mail à consulter (nom du fichier généré par ton SMTP)
MAILBOX_FILENAME = "(zakaria.ghoubir) zakaria.ghoubir@gmail.com.txt"
MAILBOX_PATH = os.path.join(MAILS_DIR, MAILBOX_FILENAME)

SEPARATOR = "-" * 30  # même séparateur que ton SMTP


def send_line(conn, s: str):
    conn.sendall((s + "\r\n").encode())


def load_messages(path: str):
    if not os.path.exists(path):
        return []

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()

    parts = content.split(SEPARATOR)
    msgs = []
    for p in parts:
        p = p.strip()
        if p:
            msgs.append(p + "\r\n")
    return msgs


def main():
    os.makedirs(MAILS_DIR, exist_ok=True)

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind((HOST, PORT))
    srv.listen(1)
    print(f"[pop3] sur {HOST}:{PORT}")
    print(f"[pop3] mailbox = {MAILBOX_PATH}")

    conn, addr = srv.accept()
    print("Connexion POP3 depuis", addr)

    try:
        send_line(conn, "+OK POP3 server ready")

        buffer = ""
        while True:
            data = conn.recv(1024)
            if not data:
                break
            buffer += data.decode(errors="replace").replace("\r", "")

            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                line = line.strip()
                if not line:
                    continue

                cmd = line.split()
                name = cmd[0].upper()

                messages = load_messages(MAILBOX_PATH)

                if name == "QUIT":
                    send_line(conn, "+OK Bye")
                    return

                elif name == "STAT":
                    total = sum(len(m.encode()) for m in messages)
                    send_line(conn, f"+OK {len(messages)} {total}")

                elif name == "LIST":
                    send_line(conn, f"+OK {len(messages)} messages")
                    for i, m in enumerate(messages, start=1):
                        send_line(conn, f"{i} {len(m.encode())}")
                    send_line(conn, ".")

                elif name == "RETR":
                    if len(cmd) != 2 or not cmd[1].isdigit():
                        send_line(conn, "-ERR Usage: RETR <num>")
                        continue
                    n = int(cmd[1])
                    if n < 1 or n > len(messages):
                        send_line(conn, "-ERR No such message")
                        continue

                    msg = messages[n - 1]
                    send_line(conn, f"+OK {len(msg.encode())} octets")
                    for l in msg.splitlines():
                        send_line(conn, l)
                    send_line(conn, ".")

                else:
                    send_line(conn, "-ERR Command not supported")

    finally:
        try:
            conn.close()
        except:
            pass
        srv.close()
        print("Serveur POP3 arrêté.")


if __name__ == "__main__":
    main()