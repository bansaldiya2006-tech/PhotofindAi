import os
import cv2
import json
from insightface.app import FaceAnalysis
from app.database import save_face

# ----------------------------------
# Load AI model once
# ----------------------------------

face_app = FaceAnalysis(name="buffalo_l")
face_app.prepare(ctx_id=0, det_size=(640, 640))


# ==================================
# Detect Faces
# ==================================

def detect_faces(
    image_path,
    faces_folder,
    embeddings_folder,
    photo_id
):

    print("detect_faces() called")

    image = cv2.imread(image_path)

    if image is None:
        return 0

    faces = face_app.get(image)

    image_name = os.path.splitext(
        os.path.basename(image_path)
    )[0]

    count = 0

    for i, face in enumerate(faces):

        x1, y1, x2, y2 = map(int, face.bbox)

        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(image.shape[1], x2)
        y2 = min(image.shape[0], y2)

        crop = image[y1:y2, x1:x2]

        filename = f"{image_name}_face_{i+1}.jpg"

        # -----------------------------
        # Save cropped face
        # -----------------------------

        cv2.imwrite(
            os.path.join(
                faces_folder,
                filename
            ),
            crop
        )

        # -----------------------------
        # Face embedding
        # -----------------------------

        embedding = face.embedding.tolist()

        embedding_data = {
            "photo_id": photo_id,
            "face_image": filename,
            "embedding": embedding
        }

        json_filename = filename.replace(
            ".jpg",
            ".json"
        )

        with open(
            os.path.join(
                embeddings_folder,
                json_filename
            ),
            "w"
        ) as f:

            json.dump(
                embedding_data,
                f
            )

        # -----------------------------
        # Save in SQLite
        # -----------------------------

        save_face(
            photo_id,
            filename,
            json.dumps(embedding)
        )

        print(f"Saving face: {filename}")

        count += 1

        print(f"Total faces in {image_name}: {count}")

    return count


# ==================================
# Get Embedding
# ==================================

def get_face_embedding(image_path):

    image = cv2.imread(image_path)

    if image is None:
        return None

    faces = face_app.get(image)

    if len(faces) == 0:
        return None

    return faces[0].embedding