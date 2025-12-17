import os


def ensure_dir(path: str):
    """
    Ensure a directory exists. Create if missing.

    Args:
        path (str): Directory path
    """
    os.makedirs(path, exist_ok=True)


def get_filename_without_ext(path: str):
    """
    Extract filename without extension.

    Args:
        path (str): File path

    Returns:
        str: filename without extension
    """
    return os.path.splitext(os.path.basename(path))[0]
