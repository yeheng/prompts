def schedule(header):
    delay = retry_delay(header)
    if delay == 0:
        return "immediate"
    if delay is None:
        return "skip"
    return f"after:{delay}"
