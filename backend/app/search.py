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

    database_faces = get_event_embeddings(
        event_name
    )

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

            image_url = (
                "http://127.0.0.1:8000/storage/"
                f"events/{folder_name}/originals/"
                f"{photo}"
            )

            best_matches[photo] = {
    "original_photo": photo,
    "face_image": face["face_image"],
    "similarity": float(score),
    "image_url": image_url,
    "filepath": face["filepath"]
}

    matches = list(best_matches.values())

    matches.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    return matches