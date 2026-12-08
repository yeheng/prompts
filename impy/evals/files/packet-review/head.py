def retry_delay(header):
    if header is None:
        return 3
    if header.strip() == "" or header.strip() == "0":
        return None
    return int(header)
