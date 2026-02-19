import socket

HOST = "127.0.0.1"
PORT = 2525



def recv_print(sock):
    r = sock.recv(1024).decode(errors="replace")
    print(r, end="")
    return r

def send_cmd(sock, text):
    print(">>", text)
    sock.sendall((text + "\r\n").encode())
    return recv_print(sock)

def main():
    expediteur = "ursuledabo1@gmail.com"
    destinataire = "zakaria.ghoubir@gmail.com"

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        recv_print(s)
        # Version 2 : gestion HELO / EHLO
        send_cmd(s, "EHLO client.local")
        send_cmd(s, "HELO client.local")

        send_cmd(s, f"MAIL FROM:<{expediteur}>")
        send_cmd(s, f"RCPT TO:<{destinataire}>")

        print(">> Contenu")
        s.sendall(b"Contenu\r\n")
        recv_print(s)

        lignes = [
            "Bonjour,",
            "VERSION 2.",
            "Merci."
        ]
        for l in lignes:
            s.sendall((l + "\r\n").encode())

        s.sendall(b".\r\n")
        recv_print(s)
        s.close()

if __name__ == "__main__":
    main()
