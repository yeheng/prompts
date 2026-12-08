def retry_delay(header):
    if header is None:
        return 3
    return int(header)
