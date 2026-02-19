import socket
import os
from datetime import datetime

HOST = "127.0.0.1"
PORT = 2525

os.makedirs("mails", exist_ok=True)


def extraire_addr(rcpt_param: str) -> str:
    s = rcpt_param.strip()
    if s.startswith("<") and s.endswith(">"):
        s = s[1:-1].strip()
    return s


def main():
    # Création du socket serveur
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind((HOST, PORT))
    srv.listen(1)
    print(f"[serveur_smtp] sur {HOST}:{PORT}")

    conn, addr = srv.accept()
    print("Connexion entrée depuis", addr)
    conn.sendall(b"220 localhost Simple SMTP Service Pret\r\n")

    expediteur = ""
    destinataire = ""

    try:
        buffer = ""
        in_data = False
        lignes_corps = []

        while True:
            data = conn.recv(1024)
            if not data:
                break
            buffer += data.decode(errors="replace")
            buffer = buffer.replace("\r", "")

            while "\n" in buffer:
                ligne, buffer = buffer.split("\n", 1)
                ligne = ligne.strip()

                # Mode réception du corps du message
                if in_data:
                    if ligne == ".":
                        # Fin du contenu : stockage si destinataire présent
                        if destinataire:
                            now = datetime.now()
                            jours_fr = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
                            mois_fr = [
                                "janvier", "février", "mars", "avril", "mai", "juin",
                                "juillet", "août", "septembre", "octobre", "novembre", "décembre"
                            ]
                            day = jours_fr[now.weekday()]
                            date_str = f"{now.day:02d} {mois_fr[now.month - 1]} {now.year}"
                            time_str = now.strftime("%H:%M")

                            local_part = destinataire.split("@")[0]
                            filename = f"({local_part}) {destinataire}.txt"
                            chemin = os.path.join("mails", filename)

                            with open(chemin, "a", encoding="utf-8") as f:
                                f.write(f"From: {expediteur}\n")
                                f.write(f"To: {destinataire}\n")
                                f.write(f"Date: {day}, {date_str} {time_str}\n")
                                for l in lignes_corps:
                                    f.write(l + "\n")
                                f.write("-" * 30 + "\n")

                            conn.sendall(b"Message stored\r\n")
                        else:
                            conn.sendall(b"Bad sequence of commands\r\n")

                        in_data = False
                        lignes_corps = []
                        continue
                    else:
                        lignes_corps.append(ligne)
                        continue

                if not ligne:
                    continue

                print("Commande reçue :", ligne)
                up = ligne.upper()

                # Version 2 : gestion HELO / EHLO
                if up.startswith("EHLO"):
                    conn.sendall(b"502 Command not implemented\r\n")
                    continue

                if up.startswith("HELO"):
                    conn.sendall(b"250 Ok\r\n")
                    continue


                if up.startswith("MAIL FROM:"):
                    # Extraire l'adresse d'expéditeur
                    try:
                        param = ligne.split(":", 1)[1].strip()
                        expediteur = extraire_addr(param)
                    except Exception:
                        expediteur = ""
                    conn.sendall(b"OK\r\n")

                elif up.startswith("RCPT TO:"):
                    # Extraire l'adresse du destinataire
                    try:
                        param = ligne.split(":", 1)[1].strip()
                        destinataire = extraire_addr(param)
                    except Exception:
                        destinataire = ""
                    conn.sendall(b"OK\r\n")

                elif up == "CONTENU":
                    # Passage en mode lecture du corps du message
                    if not destinataire:
                        conn.sendall(b"Bad sequence of commands\r\n")
                    else:
                        conn.sendall(b"End\r\n")
                        in_data = True
                        lignes_corps = []

                else:
                    conn.sendall(b"cmd inconnue\r\n")

    finally:
        try:
            conn.close()
        except Exception:
            pass
        srv.close()
        print("Serveur arrêté.")


if __name__ == "__main__":
    main()
