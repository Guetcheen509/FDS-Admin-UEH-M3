from app.core.security import hash_password, verify_password


def test_hash_is_not_the_password_and_verifies():
    hashed = hash_password("motdepasse8")
    assert "motdepasse8" not in hashed
    assert hashed.startswith("$2")
    assert verify_password("motdepasse8", hashed)
    assert not verify_password("motdepasse9", hashed)


def test_two_hashes_of_the_same_password_differ():
    assert hash_password("motdepasse8") != hash_password("motdepasse8")


def test_long_passwords_are_not_truncated():
    long_password = "a" * 100
    hashed = hash_password(long_password)
    assert verify_password(long_password, hashed)
    assert not verify_password("a" * 99, hashed)


def test_missing_or_broken_hash_never_verifies():
    assert not verify_password("x", None)
    assert not verify_password("x", "")
    assert not verify_password("x", "pas-un-hachage")
