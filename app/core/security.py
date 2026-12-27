from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher

_password_hash = PasswordHash((BcryptHasher(), Argon2Hasher()))


def hash_password(password: str) -> str:

      return _password_hash.hash(password)

def verifiy_password(plain_password : str, hashed_password:str) -> bool:

      if not plain_password or not hashed_password:
            return False
      try:
            return _password_hash.verify(plain_password, hashed_password)
      except Exception:
            return False

