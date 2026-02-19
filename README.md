# SMTP & POP3 Server – Python

## Description

This project implements a basic SMTP server and a POP3 server using Python sockets.

It allows:
- Sending emails via SMTP
- Storing emails locally
- Retrieving emails using POP3 commands

## Features

### SMTP Server
- HELO / EHLO support
- MAIL FROM / RCPT TO
- Message content handling
- Local email storage

### POP3 Server
- STAT command
- LIST command
- RETR command
- QUIT command

### Client
- SMTP client for testing
- Manual interaction possible via Telnet

## Technologies Used

- Python
- Socket Programming
- TCP/IP
- File handling

## Project Context

Academic project developed in a team of three students.

## Personal Contribution

- Implementation of POP3 server commands (STAT, LIST, RETR, QUIT)
- Message storage logic
- Testing and debugging
- Documentation contribution

## How to Run

1. Start the SMTP server:
   python serveur_smtp.py

2. Start the POP3 server:
   python serveur_pop3.py

3. Run the client:
   python smtp_client.py

