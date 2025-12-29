import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile
from fastapi import UploadFile
from typing import Optional

UPLOAD_DIR = Path("backend/static/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class FileService:
    @staticmethod
    async def save_upload_file(upload_file: UploadFile, subfolder: str = "evidence") -> Optional[str]:
        """
        Save uploaded file to local disk (static/uploads/{subfolder}).
        Returns the relative URL path.
        """
        try:
            target_dir = UPLOAD_DIR / subfolder
            target_dir.mkdir(params=True, exist_ok=True)
            
            # Generate safe filename (using original for simplicity, in prod use UUID)
            # clean_filename = f"{uuid.uuid4()}_{upload_file.filename}"
            clean_filename = upload_file.filename.replace(" ", "_")
            file_path = target_dir / clean_filename
            
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(upload_file.file, buffer)
                
            return f"/static/uploads/{subfolder}/{clean_filename}"
        except Exception as e:
            print(f"File upload failed: {e}")
            return None
