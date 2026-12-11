from argon2 import PasswordHasher, Type
from argon2.exceptions import VerificationError, InvalidHashError

# argon2 is a password hashing algorithm that is resistant to brute-force attacks and dictionary attacks.

# PasswordHasher is a class from the argon2 library that provides methods to generate and verify password hashes.
ph = PasswordHasher()  # uses the default values recommended by the library (Argon2id)

# Generates the hash for the password
def hash_password(password):
    hashed = ph.hash(password) # ph.hash() is the method that generates the password hash using the parameters defined in the PasswordHasher instance.
    return hashed

# Checks the password, whether the hash matches.
def verify_password(hashed, password):
    try: 
        ph.verify(hashed, password) # ph.verify() is the method that checks whether the provided password matches the stored hash.
        return True
    except (VerificationError, InvalidHashError): 
        return False
