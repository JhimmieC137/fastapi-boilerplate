import bcrypt


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: The password to hash
        
    Returns:
        str: The hashed password
        
    Note:
        Bcrypt has a 72-byte limit. Passwords are automatically truncated 
        to 72 bytes if they exceed this limit.
    """
    # Encode to bytes and truncate to 72 bytes to respect bcrypt's limit
    password_bytes = password.encode('utf-8')[:72]
    
    # Generate salt and hash the password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    
    # Return as string
    return hashed.decode('utf-8')


def verify_password(password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hashed password.
    
    Args:
        password: The plain text password to verify
        hashed_password: The hashed password to compare against
        
    Returns:
        bool: True if password matches, False otherwise
        
    Note:
        Bcrypt has a 72-byte limit. Passwords are automatically truncated 
        to 72 bytes if they exceed this limit.
    """
    # Encode to bytes and truncate to 72 bytes to match hash_password behavior
    password_bytes = password.encode('utf-8')[:72]
    hashed_bytes = hashed_password.encode('utf-8')
    
    # Verify the password
    return bcrypt.checkpw(password_bytes, hashed_bytes)


