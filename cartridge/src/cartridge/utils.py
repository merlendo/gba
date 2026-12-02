def load_bytes_file(file_path: str) -> bytes:
    with open(file_path, "rb") as f:
        return f.read()


def load_gba_rom(file_path: str) -> bytes:
    return load_bytes_file(file_path)
