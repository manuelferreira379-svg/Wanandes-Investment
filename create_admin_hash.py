import hashlib, secrets, getpass
password=getpass.getpass('Choose a strong owner password: ')
salt=secrets.token_hex(16)
digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt.encode(),310000).hex()
print('WANANDE_ADMIN_PASSWORD_HASH='+salt+'$'+digest)
