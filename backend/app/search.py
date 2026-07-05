import numpy as np

from app.database import get_event_embeddings


def cosine_similarity(vec1, vec2):

    vec1 = vec1 / np.linalg.norm(vec1)
    vec2 = vec2 / np.linalg.norm(vec2)

    return np.dot(vec1, vec2)


import numpy as np
from app.database import get_event_embeddings


def cosine_similarity(vec1, vec2):
    vec1 = vec1 / np.linalg.norm(vec1)
    vec2 = vec2 / np.linalg.norm(vec2)
    return np.dot(vec1, vec2)


def find_matches(
    selfie_embedding,
    event_name,
    threshold=0.45
):
    print(">>> find_matches() called")
    database_faces = get_event_embeddings(event_name)
    print("Total faces loaded:", len(database_faces))

    from collections import Counter

    photos = [face["original_photo"] for face in database_faces]
    print(Counter(photos))

    best_matches = {}

    print("\n========== SEARCH RESULTS ==========\n")

    for face in database_faces:

        score = cosine_similarity(
            selfie_embedding,
            face["embedding"]
        )

        print("--------------------------------")
        print("Photo      :", face["original_photo"])
        print("Similarity :", score)

        if score < threshold:
            continue

        photo = face["original_photo"]

        if (
            photo not in best_matches
            or score > best_matches[photo]["similarity"]
        ):

            folder_name = (
                event_name
                .lower()
                .replace(" ", "-")
            )

            relative_path = (
                f"/storage/events/{folder_name}/originals/"
                f"{face['original_photo']}"
            )

            best_matches[photo] = {
                "original_photo": photo,
                "face_image": face["face_image"],
                "similarity": float(score),
                "filepath": face["filepath"],
                "relative_path": relative_path
            }

    matches = list(best_matches.values())

    matches.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    return matches