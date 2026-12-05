from app.security import hash_password, verify_password

def test_password_hash_round_trip():
    encoded = hash_password("correct-horse-battery")
    assert verify_password("correct-horse-battery", encoded)
    assert not verify_password("incorrect-password", encoded)

def test_password_hash_uses_unique_salts():
    assert hash_password("same-password") != hash_password("same-password")
