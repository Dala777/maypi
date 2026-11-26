from fastapi import UploadFile, HTTPException
import os
import shutil

def get_absolute_static_path(relative_path: str | None) -> str:
    """Resuelve una ruta guardada en BD contra el directorio del backend.

    Las rutas se guardan como 'static/missing/archivo.png' (relativas), por lo
    que depender del directorio de trabajo del proceso hacía que las imágenes
    no se encontraran según dónde se iniciara la API.
    """
    if not relative_path:
        return ""
    if os.path.isabs(relative_path):
        return relative_path
    backend_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(backend_root, relative_path)


def save_image_file(avatar: UploadFile, name: str, last_name: str, code: str, path: str) -> str:
    if not avatar.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="El archivo no es una imagen válida")

    file_extension = avatar.filename.split(".")[-1]
    filename = f"{name}_{last_name}_{code}.{file_extension}".replace(" ", "_")
    relative_path = os.path.join("static", f"{path}", filename)
    absolute_path = get_absolute_static_path(relative_path)
    os.makedirs(os.path.dirname(absolute_path), exist_ok=True)

    if os.path.exists(absolute_path):
        os.remove(absolute_path)

    with open(absolute_path, "wb") as buffer:
        shutil.copyfileobj(avatar.file, buffer)

    return relative_path

