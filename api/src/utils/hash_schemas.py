
from flask_bcrypt import Bcrypt
bcrypt = Bcrypt()

def hash_psw_bcrypt(password:str)->str:
        return bcrypt.generate_password_hash(password).decode("utf-8")

def verify_password(real_hash: str, target_hash: str) -> bool:
    try:
        result = bcrypt.check_password_hash(real_hash, target_hash)
    except Exception as e:
        print(e)
        return False
    return result