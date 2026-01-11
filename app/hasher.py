from argon2 import PasswordHasher
import os
from cryptography.fernet import Fernet
import dotenv
dotenv.load_dotenv()
hasher=PasswordHasher(time_cost=1,parallelism=1)
fernetKey=os.getenv('PEPPER').encode()
fernet=Fernet(fernetKey)
#hashes given password
def hash_password(password):
    pepper=os.getenv('PEPPER')
    secret=(password+pepper)
    return hasher.hash(secret)

#verifies given password against given hash
def verify_password(stored_hash,password):
    pepper=os.getenv('PEPPER')
    secret=(password+pepper)
    try:
        return hasher.verify(stored_hash,secret)
    except:
        return False






   

