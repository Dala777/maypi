from fastapi import UploadFile, HTTPException
import base64
import mimetypes
import os
import shutil

def is_data_uri(value) -> bool:
    return isinstance(value, str) and value.startswith("data:")


def data_uri_to_base64(value: str) -> str:
    if is_data_uri(value):
        return value.split(",", 1)[1]
    return value or ""


def file_to_data_uri(path: str | None) -> str:
    """Convierte un archivo local en data URI para guardarlo en la BD.

    La columna 'photo' ya es Text, así que no hace falta migrar el esquema.
    Las imágenes dejan de depender del filesystem del contenedor.
    """
    absolute_path = get_absolute_static_path(path)
    if not absolute_path or not os.path.exists(absolute_path):
        return ""
    mime_type, _ = mimetypes.guess_type(absolute_path)
    if not mime_type:
        mime_type = "application/octet-stream"
    with open(absolute_path, "rb") as f:
        return f"data:{mime_type};base64," + base64.b64encode(f.read()).decode("utf-8")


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

