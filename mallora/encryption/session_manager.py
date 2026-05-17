import os
import secrets
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

class SessionManager:
    def __init__(self):
        self.sessions = {}

    def create_session(self, device_id):
        session_id = secrets.token_hex(16)
        key = secrets.token_bytes(32) # AES-256
        self.sessions[session_id] = {
            "device_id": device_id,
            "key": key
        }
        return session_id, key

    def get_session(self, session_id):
        return self.sessions.get(session_id)

    def encrypt_data(self, key, data):
        iv = os.urandom(16)
        cipher = Cipher(algorithms.AES(key), modes.CFB(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(data) + encryptor.finalize()
        return iv + ciphertext

    def decrypt_data(self, key, encrypted_data):
        iv = encrypted_data[:16]
        ciphertext = encrypted_data[16:]
        cipher = Cipher(algorithms.AES(key), modes.CFB(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        return decryptor.update(ciphertext) + decryptor.finalize()
