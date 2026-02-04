#!/usr/bin/env python3
"""
DockerPot: A Simple Telnet Honeypot
Author: Aleksandr Nikolsky (github.com/al14108)
"""

import socket
import threading
import datetime
import sys


class TelnetHoneypot:
    def __init__(self, host='0.0.0.0', port=2323):
        self.host = host
        self.port = port
        self.server_socket = None

    def log_message(self, client_ip, message):
        """Log client activity with timestamp and IP address"""
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [IP: {client_ip}] DATA: {message}"
        print(log_entry, flush=True)

    def handle_client(self, client_socket, client_address):
        """Handle individual client connection"""
        client_ip = client_address[0]
        
        try:
            self.log_message(client_ip, "New connection established")
            
            # Send welcome message
            welcome_msg = b"Welcome to DockerPot Telnet service!\r\n"
            client_socket.send(welcome_msg)
            
            # Send login prompt
            client_socket.send(b"login: ")
            
            login_received = False
            
            while True:
                # Receive data from client
                data = client_socket.recv(1024)
                
                if not data:
                    self.log_message(client_ip, "Connection closed by client")
                    break
                
                # Decode and log the received data
                try:
                    decoded_data = data.decode('utf-8', errors='ignore').strip()
                    if decoded_data:
                        self.log_message(client_ip, decoded_data)
                except Exception as e:
                    self.log_message(client_ip, f"Binary data: {data.hex()}")
                
                # Simulate telnet service responses
                if not login_received:
                    # First input is treated as login
                    client_socket.send(b"Password: ")
                    login_received = True
                else:
                    # Second input is treated as password
                    client_socket.send(b"\r\nLogin incorrect\r\n")
                    client_socket.send(b"login: ")
                    login_received = False
                    
        except Exception as e:
            self.log_message(client_ip, f"Error handling client: {str(e)}")
        finally:
            client_socket.close()
            self.log_message(client_ip, "Connection closed")

    def start(self):
        """Start the honeypot server"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            
            print(f"[*] DockerPot Telnet Honeypot started on {self.host}:{self.port}", flush=True)
            print(f"[*] Waiting for connections...", flush=True)
            
            while True:
                client_socket, client_address = self.server_socket.accept()
                
                # Handle each client in a separate thread
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_address)
                )
                client_thread.daemon = True
                client_thread.start()
                
        except KeyboardInterrupt:
            print("\n[*] Shutting down honeypot...", flush=True)
        except Exception as e:
            print(f"[!] Error: {str(e)}", flush=True)
        finally:
            if self.server_socket:
                self.server_socket.close()
            sys.exit(0)


if __name__ == "__main__":
    honeypot = TelnetHoneypot()
    honeypot.start()
