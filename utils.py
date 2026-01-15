def chunks(lst, n):
    """Yield successive n-sized chunks from lst."""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]


def telnet_auth(t, username, password, success_match):
    pre_username = t.read_until(b"Username:")
    assert pre_username.endswith(b"Username:"), \
        f"Expected 'Username:' prompt, got {pre_username}"
    t.write(username.encode("ascii") + b"\n")
    pre_password = t.read_until(b"Password:")
    if t.eof:
        assert pre_password.lstrip().startswith(b"ERROR: User does not exist"), \
            f"Expected 'ERROR: User does not exist', got {pre_password.decode('ascii')}"
        return False
    t.write(password.encode("ascii") + b"\n")
    post_password = t.read_until(success_match)
    if t.eof:
        assert post_password.lstrip().startswith(b"ERROR: Wrong password"), \
            f"Expected 'ERROR: Wrong password', got {post_password.decode('ascii')}"
        return False
    return True
