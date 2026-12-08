def read_field(raw):
    return raw.split("=", 1)[1]


def units(value):
    return value.replace("ms", "s")


def show(raw):
    return units(read_field(raw))
