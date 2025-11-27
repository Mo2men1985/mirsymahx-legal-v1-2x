
import os, socket

def check_online(timeout: float = 0.6) -> bool:
    """Return True if likely online, False otherwise.
    - If MIRSYMA_MODE=offline → False.
    - Else: attempt a tiny TCP connect to 1.1.1.1:53.
    """
    mode = os.getenv("MIRSYMA_MODE", "offline").lower()
    if mode == "offline":
        return False
    try:
        with socket.create_connection(("1.1.1.1", 53), timeout=timeout):
            return True
    except Exception:
        return False
