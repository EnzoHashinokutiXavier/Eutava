from argon2 import PasswordHasher, Type
from argon2.exceptions import VerificationError, InvalidHashError

# argon2 é um algoritmo de hashing de senha que é resistente a ataques de força bruta e ataques de dicionário. 

# PasswordHasher é uma classe da biblioteca argon2 que fornece métodos para gerar e verificar hashes de senha.
ph = PasswordHasher()  # usa os valores padrão recomendados pela biblioteca (Argon2id)

# Gera o hash pra senha
def hash_password(password):
    hashed = ph.hash(password) # ph.hash() é o método que gera o hash da senha usando os parâmetros definidos na instância PasswordHasher.
    return hashed

# Verifica a senha se o hash bate.
def verify_password(hashed, password):
    try: 
        ph.verify(hashed, password) # ph.verify() é o método que verifica se a senha fornecida corresponde ao hash armazenado. 
        return True
    except (VerificationError, InvalidHashError): 
        return False
