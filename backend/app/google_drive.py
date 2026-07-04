from google.oauth2 import service_account
from googleapiclient.discovery import build
import os
import re

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

SERVICE_ACCOUNT_FILE = os.path.join(
    BASE_DIR,
    "credentials",
    "google-drive.json"
)

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]


def get_drive_service():

    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES
    )

    service = build(
        "drive",
        "v3",
        credentials=credentials
    )

    return service


def extract_folder_id(link):

    match = re.search(
        r"/folders/([a-zA-Z0-9_-]+)",
        link
    )

    if match:
        return match.group(1)

    return None


def list_images(folder_link):

    folder_id = extract_folder_id(folder_link)

    print("Folder ID:", folder_id)

    if folder_id is None:
        return []

    service = get_drive_service()

    results = service.files().list(
        q=f"'{folder_id}' in parents",
        fields="files(id,name,mimeType)"
    ).execute()

    files = results.get("files", [])

    print("\n===== FILES FOUND =====")

    for file in files:
        print(file)

    print("=======================\n")

    return [
        file
        for file in files
        if file["mimeType"].startswith("image/")
    ]

from googleapiclient.http import MediaIoBaseDownload
import io


def download_images(folder_link, destination_folder):

    os.makedirs(destination_folder, exist_ok=True)

    service = get_drive_service()

    files = list_images(folder_link)

    downloaded_files = []

    for file in files:

        print("Downloading:", file["name"])

        request = service.files().get_media(
            fileId=file["id"]
        )

        filepath = os.path.join(
            destination_folder,
            file["name"]
        )

        fh = io.FileIO(
            filepath,
            "wb"
        )

        downloader = MediaIoBaseDownload(
            fh,
            request
        )

        done = False

        while not done:
            status, done = downloader.next_chunk()

        downloaded_files.append(filepath)

    return downloaded_files