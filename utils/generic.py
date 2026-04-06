
def str_to_bool(s):
    """
    Converts a string to a boolean, handling various truthy/falsy values case-insensitively.
    """
    s = s.lower().strip() # Normalize the string
    if s in ('yes', 'true', 'on', '1', 't', 'y'):
        return True
    elif s in ('no', 'false', 'off', '0', 'f', 'n'):
        return False
    else:
        # Optional: handle invalid input (e.g., raise an error or return a default)
        raise ValueError(f"Invalid truth value {s!r}")