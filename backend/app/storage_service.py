
import requests
from urllib.parse import quote

from .config import settings



def _headers():
    if not settings.supabase_url or not settings.supabase_secret_key:
        raise RuntimeError("Supabase credentials are missing.")

    if not settings.supabase_service_role_key:
        raise RuntimeError("Supabase service role key is missing.")

    return {
        "apikey": settings.supabase_secret_key,
        "Authorization": f"Bearer {settings.supabase_service_role_key}",
    }


def _object_url(object_path: str) -> str:
    bucket = quote(settings.supabase_bucket, safe="")
    path = quote(object_path, safe="/")
    return (
        f"{settings.supabase_url.rstrip('/')}"
        f"/storage/v1/object/{bucket}/{path}"
    )


def upload_file(object_path: str, data: bytes, content_type: str):
    headers = _headers()
    headers["Content-Type"] = content_type

    response = requests.post(
        _object_url(object_path),
        headers=headers,
        data=data,
        timeout=120,
    )

    if response.status_code not in (200, 201):
        raise RuntimeError(
            f"Supabase upload failed: {response.status_code} "
            f"{response.text}"
        )

    return object_path


def download_file(object_path: str) -> bytes:
    url = _object_url(object_path).replace(
        "/storage/v1/object/",
        "/storage/v1/object/authenticated/",
        1,
    )

    response = requests.get(
        url,
        headers=_headers(),
        timeout=120,
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Supabase download failed: {response.status_code} "
            f"{response.text}"
        )

    return response.content


def delete_file(object_path: str):
    response = requests.delete(
        _object_url(object_path),
        headers=_headers(),
        timeout=120,
    )

    if response.status_code not in (200, 204):
        raise RuntimeError(
            f"Supabase delete failed: {response.status_code} "
            f"{response.text}"
        )
