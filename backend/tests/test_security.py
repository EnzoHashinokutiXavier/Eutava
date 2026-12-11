from app.security import hash_password, verify_password

# test for the password hash
def test_hash_password():
    password = "my_secure_password"
    hashed = hash_password(password)
    
    # Checks that the hash is not None and is not equal to the original password
    assert hashed is not None
    assert hashed != password

# test for the password verification
def test_verify_password():
    password = "my_secure_password"
    hashed = hash_password(password)
    
    # Checks that the verification is True for the correct password
    assert verify_password(hashed, password) is True
    
    # Checks that the verification is False for an incorrect password
    assert verify_password(hashed, "wrong_password") is False