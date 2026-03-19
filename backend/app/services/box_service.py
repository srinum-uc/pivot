import io
from boxsdk import CCGAuth, Client
from boxsdk.exception import BoxAPIException
from app.core.config import settings

_box_client: Client | None = None


def get_box_client() -> Client:
    global _box_client
    if _box_client is None:
        auth = CCGAuth(
            client_id=settings.box_client_id,
            client_secret=settings.box_client_secret,
            enterprise_id=settings.box_enterprise_id,
        )
        _box_client = Client(auth)
    return _box_client


def get_or_create_resumes_folder() -> object:
    """Returns the 'resumes' subfolder inside the project Box folder, creating it if needed."""
    client = get_box_client()
    project_folder = client.folder(settings.box_folder_id)

    for item in project_folder.get_items():
        if item.type == "folder" and item.name == "resumes":
            return client.folder(item.id)

    return project_folder.create_subfolder("resumes")


async def upload_resume_to_box(file_bytes: bytes, filename: str, employee_id: int) -> str:
    resumes_folder = get_or_create_resumes_folder()
    box_filename = filename

    # Overwrite if a resume for this employee already exists
    try:
        for item in resumes_folder.get_items():
            if item.name == box_filename:
                get_box_client().file(item.id).update_contents_with_stream(io.BytesIO(file_bytes))
                return item.id
    except BoxAPIException:
        pass

    uploaded = resumes_folder.upload_stream(io.BytesIO(file_bytes), box_filename)
    return uploaded.id


def get_or_create_jobs_folder() -> object:
    """Returns the 'jobs' subfolder inside the project Box folder, creating it if needed."""
    client = get_box_client()
    project_folder = client.folder(settings.box_folder_id)

    for item in project_folder.get_items():
        if item.type == "folder" and item.name == "jobs":
            return client.folder(item.id)

    return project_folder.create_subfolder("jobs")


def list_jobs_folder() -> list[dict]:
    """Returns list of PDF file metadata from the Box /jobs/ subfolder."""
    folder = get_or_create_jobs_folder()
    return [
        {"id": item.id, "name": item.name}
        for item in folder.get_items()
        if item.type == "file" and item.name.lower().endswith(".pdf")
    ]


def download_file(file_id: str) -> bytes:
    """Downloads a file from Box and returns its bytes."""
    client = get_box_client()
    return client.file(file_id).content()
