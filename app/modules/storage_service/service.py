from fastapi import HTTPException,UploadFile
import uuid

from app.core.config import get_settings
from app.core.storage_file import get_storage

settings=get_settings()


_VIDEO_URL_PREFIX = "/api/uploads/video"
_PICTURE_URL_PREFIX = "/api/uploads/picture"

_BASE_URL = get_settings().base_url

_VIDEO_TYPES = {
    "mp4": "video/mp4",
    "webm": "video/webm",
    "mov": "video/quicktime",
}
_MAX_VIDEO_SIZE = 50 * 1024 * 1024  # 50 Mo

_PICTURE_TYPES = {
    "jpg": "picture/jpg",
    "png": "picture/png",
    "jpeg": "picture/jpeg",
}
_MAX_PICTURE_SIZE = 50 * 1024 * 1024


def _storage():
    return get_storage()

class StorageService:
    @staticmethod
    def _looks_like_video(head: bytes) -> bool:
        # mp4/mov : "ftyp" aux octets 4..8 ; webm/mkv : signature EBML
        return head[4:8] == b"ftyp" or head[:4] == b"\x1a\x45\xdf\xa3"

    @staticmethod
    def _looks_like_picture(head: bytes) -> bool:
        # mp4/mov : "ftyp" aux octets 4..8 ; webm/mkv : signature EBML
        return head[4:8] == b"ftyp" or head[:4] == b"\x1a\x45\xdf\xa3"
    
    async def _save_video(self, video: UploadFile) -> str:
        extension = (video.filename or "").rsplit(".", 1)[-1].lower()
        if extension not in _VIDEO_TYPES:
            raise HTTPException(status_code=400, detail="Unauthorized format")
    
        content = await video.read()
        if not content:
            raise HTTPException(status_code=400, detail="Empty video")
        if len(content) > _MAX_VIDEO_SIZE:
            raise HTTPException(status_code=413, detail="Video too large")
        if not self._looks_like_video(content[:16]):
            raise HTTPException(status_code=400, detail="Invalid video file")
    
        file_name = f"{uuid.uuid4()}.{extension}"
        storage_key = f"uploads/video/{file_name}"
    
        await _storage().save_bytes(storage_key, content, _VIDEO_TYPES[extension])
    
        return f"{_BASE_URL}{_VIDEO_URL_PREFIX}/{file_name}"


    async def _save_picture(self, picture: UploadFile) -> str:
        extension = (picture.filename or "").rsplit(".", 1)[-1].lower()
        if extension not in _PICTURE_TYPES:
            raise HTTPException(status_code=400, detail="Unauthorized format")
        
        content = await picture.read()
        if not content:
            raise HTTPException(status_code=400, detail="Empty picture")
        if len(content) > _MAX_PICTURE_SIZE:
            raise HTTPException(status_code=413, detail="picture too large")
        if not self._looks_like_picture(content[:16]):
            raise HTTPException(status_code=400, detail="Invalid picture file")
        
        file_name = f"{uuid.uuid4()}.{extension}"
        storage_key = f"uploads/picture/{file_name}"
        
        await _storage().save_bytes(storage_key, content, _PICTURE_TYPES[extension])
        
        return f"{_BASE_URL}{_PICTURE_URL_PREFIX}/{file_name}"
        
    