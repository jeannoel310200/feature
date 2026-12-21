from pathlib import Path
_UPLOAD_ROOT = Path("uploads")


def _strip_root(key: str) -> str:
    """Les clés de stockage commencent déjà par `uploads/`."""
    return key[len("uploads/") :] if key.startswith("uploads/") else key


class StorageDriver:
    async def save_bytes(self, key: str, content: bytes, content_type: str) -> None:
        raise NotImplementedError

    async def read_bytes(self, key: str) -> bytes:
        raise NotImplementedError

    async def exists(self, key: str) -> bool:
        raise NotImplementedError

    async def delete(self, key: str) -> None:
        raise NotImplementedError

class LocalStorageDriver(StorageDriver):
    """Repli développement/tests : conserve l'ancien layout ``uploads/...``."""

    async def save_bytes(self, key: str, content: bytes, content_type: str) -> None:
        target = _UPLOAD_ROOT / _strip_root(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    async def read_bytes(self, key: str) -> bytes:
        target = _UPLOAD_ROOT / _strip_root(key)
        if not target.is_file():
            raise FileNotFoundError(key)
        return target.read_bytes()

    async def exists(self, key: str) -> bool:
        return (_UPLOAD_ROOT / _strip_root(key)).is_file()

    async def delete(self, key: str) -> None:
        target = _UPLOAD_ROOT / _strip_root(key)
        if target.is_file():
            target.unlink()


def get_storage() -> StorageDriver:
    return LocalStorageDriver()
