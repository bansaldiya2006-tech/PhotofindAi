from requests import request

from app.face_detector import (
    detect_faces,
    get_face_embedding
)
from app.search import find_matches
from app.google_drive import download_images
from app.database import (
    create_database,
    create_event as db_create_event,
    get_events,
    get_event_by_name,
    save_photo,
    delete_event
)

import os
import shutil
import zipfile
import glob
import tempfile
import zipfile


from fastapi import FastAPI, UploadFile, File, Form, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()
print("********** THIS IS MY MAIN.PY **********")

# -----------------------------------
# Base Directory
# -----------------------------------

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

# -----------------------------------
# Static Files
# -----------------------------------

app.mount(
    "/storage",
    StaticFiles(
        directory=os.path.join(BASE_DIR, "storage")
    ),
    name="storage"
)

# -----------------------------------
# Database
# -----------------------------------

create_database()

# -----------------------------------
# CORS
# -----------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Temporary for deployment,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():

    return {
        "message": "PhotoFind AI Backend Running"
    }


# ===================================
# EVENT MODEL
# ===================================

class Event(BaseModel):
    name: str
    description: str

class DriveImport(BaseModel):
    event_name: str
    drive_link: str

# ===================================
# GET ALL EVENTS
# ===================================

@app.get("/events")
def events():

    events = get_events()

    result = []

    for event in events:

        result.append({
            "id": event[0],
            "name": event[1],
            "description": event[2]
        })

    return result


# ===================================
# CREATE EVENT
# ===================================

@app.post("/create-event")
def create_event(event: Event):

    folder_name = event.name.lower().replace(" ", "-")

    try:

        db_create_event(
            event.name,
            event.description
        )

    except Exception:

        return {
            "success": False,
            "message": "Event already exists."
        }

    event_path = os.path.join(
        BASE_DIR,
        "storage",
        "events",
        folder_name
    )

    os.makedirs(
        os.path.join(event_path, "originals"),
        exist_ok=True
    )

    os.makedirs(
        os.path.join(event_path, "faces"),
        exist_ok=True
    )

    os.makedirs(
        os.path.join(event_path, "embeddings"),
        exist_ok=True
    )

    os.makedirs(
        os.path.join(event_path, "results"),
        exist_ok=True
    )

    return {
        "success": True,
        "message": f"{event.name} created successfully!"
    }


# ===================================
# UPLOAD PHOTOS
# ===================================

@app.post("/upload-photos")
def upload_photos(

    event_name: str = Form(...),
    photos: list[UploadFile] = File(...)

):

    print("========== UPLOAD ENDPOINT HIT ==========")

    folder_name = event_name.lower().replace(" ", "-")

    event_id = get_event_by_name(event_name)

    print("Event ID:", event_id)

    if event_id is None:

        return {
            "success": False,
            "message": "Event not found."
        }

    
    originals_path = os.path.join(
        BASE_DIR,
        "storage",
        "events",
        folder_name,
        "originals"
    )

    faces_folder = os.path.join(
        BASE_DIR,
        "storage",
        "events",
        folder_name,
        "faces"
    )

    embeddings_folder = os.path.join(
        BASE_DIR,
        "storage",
        "events",
        folder_name,
        "embeddings"
    )

    os.makedirs(originals_path, exist_ok=True)
    os.makedirs(faces_folder, exist_ok=True)
    os.makedirs(embeddings_folder, exist_ok=True)

    uploaded = 0

    for photo in photos:

        file_path = os.path.join(
            originals_path,
            photo.filename
        )

        with open(file_path, "wb") as buffer:

            shutil.copyfileobj(
                photo.file,
                buffer
            )

        # --------------------------------
        # Save photo in database
        # --------------------------------

        photo_id = save_photo(
            event_id,
            photo.filename,
            file_path
        )

        print("Photo ID:", photo_id)

        detected = detect_faces(
           file_path,
    faces_folder,
    embeddings_folder,
    photo_id
)

        print(
            f"{photo.filename}: {detected} faces detected"
        )

        uploaded += 1

    return {
        "success": True,
        "message": f"{uploaded} photos uploaded successfully!"
    }

@app.post("/import-drive")
def import_drive(data: DriveImport):

    try:

        print("========== IMPORT DRIVE ==========")

        event_name = data.event_name
        drive_link = data.drive_link

        print("Event:", event_name)
        print("Drive Link:", drive_link)

        folder_name = event_name.lower().replace(" ", "-")

        event_id = get_event_by_name(event_name)

        print("Event ID:", event_id)

        if event_id is None:
            return {
                "success": False,
                "message": "Event not found."
            }

        originals_path = os.path.join(
            BASE_DIR,
            "storage",
            "events",
            folder_name,
            "originals"
        )

        faces_folder = os.path.join(
            BASE_DIR,
            "storage",
            "events",
            folder_name,
            "faces"
        )

        embeddings_folder = os.path.join(
            BASE_DIR,
            "storage",
            "events",
            folder_name,
            "embeddings"
        )

        os.makedirs(originals_path, exist_ok=True)
        os.makedirs(faces_folder, exist_ok=True)
        os.makedirs(embeddings_folder, exist_ok=True)

        downloaded_files = download_images(
            drive_link,
            originals_path
        )

        print("Downloaded:", downloaded_files)

        total = 0

        for filepath in downloaded_files:

            filename = os.path.basename(filepath)

            photo_id = save_photo(
                event_id,
                filename,
                filepath
            )

            detect_faces(
                filepath,
                faces_folder,
                embeddings_folder,
                photo_id
            )

            total += 1

        return {
            "success": True,
            "message": f"{total} photos imported successfully."
        }

    except Exception as e:

        import traceback
        traceback.print_exc()

        return {
            "success": False,
            "message": str(e)
        }
    


# ===================================
# UPLOAD ZIP
# ===================================

@app.post("/upload-zip")
def upload_zip(
    event_name: str = Form(...),
    zip_file: UploadFile = File(...)
):

    try:

        print("STEP 2", flush=True)
        


        temp_folder = os.path.join(
            BASE_DIR,
            "storage",
            "temp_upload"
        )

        # Delete previous temporary folder
        if os.path.exists(temp_folder):
            shutil.rmtree(temp_folder)

        # Create fresh temporary folder
        os.makedirs(temp_folder)

        zip_path = os.path.join(
            temp_folder,
            zip_file.filename
        )

        with open(zip_path, "wb") as buffer:
            shutil.copyfileobj(
                zip_file.file,
                buffer
            )

        print("ZIP Saved", flush=True)

        with zipfile.ZipFile(zip_path, "r") as zip_ref:

            print(zip_ref.namelist(), flush=True)

            zip_ref.extractall(temp_folder)

        print("ZIP Extracted", flush=True)

        image_files = []

        for root, _, files in os.walk(temp_folder):

            for file in files:

                if file.lower().endswith((".jpg", ".jpeg", ".png")):

                    image_files.append(
                        os.path.join(root, file)
                    )
        print("=" * 60)
        print("TOTAL IMAGES:", len(image_files))
        for img in image_files:
          print(img)
        print("=" * 60)
        print("Images found:")
        print(image_files)

        folder_name = event_name.lower().replace(" ", "-")

        event_id = get_event_by_name(event_name)

        if event_id is None:
            return {
                "success": False,
                "message": "Event not found."
            }

        originals_path = os.path.join(
            BASE_DIR,
            "storage",
            "events",
            folder_name,
            "originals"
        )

        faces_folder = os.path.join(
            BASE_DIR,
            "storage",
            "events",
            folder_name,
            "faces"
        )

        embeddings_folder = os.path.join(
            BASE_DIR,
            "storage",
            "events",
            folder_name,
            "embeddings"
        )

        os.makedirs(originals_path, exist_ok=True)
        os.makedirs(faces_folder, exist_ok=True)
        os.makedirs(embeddings_folder, exist_ok=True)

        total = 0

        for image_path in image_files:

            filename = os.path.basename(image_path)

            destination = os.path.join(
                originals_path,
                filename
            )

            if os.path.exists(destination):
                os.remove(destination)

            shutil.move(
                image_path,
                destination
            )
            print("Saving photo:", filename)
            photo_id = save_photo(
                event_id,
                filename,
                destination
            )

            detect_faces(
                destination,
                faces_folder,
                embeddings_folder,
                photo_id
            )

            total += 1

        shutil.rmtree(temp_folder)

        return {
            "success": True,
            "message": f"{total} photos uploaded successfully."
        }

    except Exception as e:

        import traceback

        traceback.print_exc()

        return {
            "success": False,
            "message": str(e)
        }
     

# ===================================
# SEARCH FACE
# ===================================

@app.post("/search-face")
def search_face(
    request: Request,

    event_name: str = Form(...),
    selfie: UploadFile = File(...)

):

    temp_folder = os.path.join(
        BASE_DIR,
        "storage",
        "temp"
    )

    os.makedirs(
        temp_folder,
        exist_ok=True
    )

    selfie_path = os.path.join(
        temp_folder,
        selfie.filename
    )

    with open(
        selfie_path,
        "wb"
    ) as buffer:

        shutil.copyfileobj(
            selfie.file,
            buffer
        )

    embedding = get_face_embedding(
        selfie_path
    )

    if embedding is None:

        return {
            "success": False,
            "message": "No face detected."
        }

    print(">>> search_face endpoint started")

    matches = find_matches(
    embedding,
    event_name
)

    print(">>> find_matches returned")

    for match in matches:
     match["image_url"] = (
        str(request.base_url).rstrip("/")
        + match["relative_path"]
    )
    match.pop("relative_path", None)

    return {
    "success": True,
    "matches": matches
}

@app.get("/download-photo")
def download_photo(path: str):

    return FileResponse(
        path=path,
        filename=os.path.basename(path),
        media_type="application/octet-stream"
    )

@app.post("/download-all")
def download_all(files: list[str]):

    temp_zip = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".zip"
    )

    with zipfile.ZipFile(
        temp_zip.name,
        "w",
        zipfile.ZIP_DEFLATED
    ) as zipf:

        for file_path in files:

            if os.path.exists(file_path):

                zipf.write(
                    file_path,
                    arcname=os.path.basename(file_path)
                )

    return FileResponse(
        temp_zip.name,
        filename="matched_photos.zip",
        media_type="application/zip"
    )

@app.delete("/delete-event")
def delete_event_api(event_name: str):

    folder_name = (
        event_name
        .lower()
        .replace(" ", "-")
    )

    event_folder = os.path.join(
        BASE_DIR,
        "storage",
        "events",
        folder_name
    )

    success = delete_event(event_name)

    if not success:
        return {
            "success": False,
            "message": "Event not found."
        }

    if os.path.exists(event_folder):
        shutil.rmtree(event_folder)

    return {
        "success": True,
        "message": "Event deleted successfully."
    }