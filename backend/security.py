from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)
# Take the password typed at login and the doctor's saved hash.
# Return True if the password matches the hash, or False if it doesn't.

def get_password_hash(password):
    return password_hash.hash(password)

