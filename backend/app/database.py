import sqlite3
import os
import json
import numpy as np

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

DATABASE_PATH = os.path.join(
    BASE_DIR,
    "database",
    "faces.db"
)


def create_database():

    os.makedirs(
        os.path.dirname(DATABASE_PATH),
        exist_ok=True
    )

    conn = sqlite3.connect(DATABASE_PATH)

    cursor = conn.cursor()

    # -------------------------
    # EVENTS
    # -------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # -------------------------
    # PHOTOS
    # -------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS photos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER,
            filename TEXT,
            filepath TEXT,
            FOREIGN KEY(event_id)
            REFERENCES events(id)
        )
    """)

    # -------------------------
    # FACES
    # -------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS faces(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            photo_id INTEGER,
            face_image TEXT,
            embedding TEXT,
            FOREIGN KEY(photo_id)
            REFERENCES photos(id)
        )
    """)

    conn.commit()
    conn.close()


# =====================================
# EVENT FUNCTIONS
# =====================================

def create_event(name, description):

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO events(name, description)
        VALUES(?, ?)
        """,
        (name, description)
    )

    conn.commit()

    event_id = cursor.lastrowid

    conn.close()

    return event_id


def get_events():

    conn = sqlite3.connect(DATABASE_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, description
        FROM events
        ORDER BY id DESC
    """)

    events = cursor.fetchall()

    conn.close()

    return events


def get_event_by_name(name):

    conn = sqlite3.connect(DATABASE_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id
        FROM events
        WHERE LOWER(name)=LOWER(?)
        """,
        (name,)
    )

    row = cursor.fetchone()

    conn.close()

    if row is None:
        return None

    return row[0]


# =====================================
# PHOTO FUNCTIONS
# =====================================

def save_photo(
    event_id,
    filename,
    filepath
):

    conn = sqlite3.connect(DATABASE_PATH)

    cursor = conn.cursor()

    # Check if this photo already exists in THIS event
    cursor.execute(
        """
        SELECT id
        FROM photos
        WHERE event_id = ?
        AND filename = ?
        """,
        (
            event_id,
            filename
        )
    )

    row = cursor.fetchone()

    if row:

        photo_id = row[0]

        # Remove old face embeddings of this photo
        cursor.execute(
            """
            DELETE FROM faces
            WHERE photo_id = ?
            """,
            (photo_id,)
        )

        # Update filepath
        cursor.execute(
            """
            UPDATE photos
            SET filepath = ?
            WHERE id = ?
            """,
            (
                filepath,
                photo_id
            )
        )

    else:

        cursor.execute(
            """
            INSERT INTO photos(
                event_id,
                filename,
                filepath
            )
            VALUES (?, ?, ?)
            """,
            (
                event_id,
                filename,
                filepath
            )
        )

        photo_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return photo_id


# =====================================
# FACE FUNCTIONS
# =====================================

def save_face(
    photo_id,
    face_image,
    embedding
):

    conn = sqlite3.connect(DATABASE_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO faces(
            photo_id,
            face_image,
            embedding
        )
        VALUES (?, ?, ?)
        """,
        (
            photo_id,
            face_image,
            embedding
        )
    )

    conn.commit()

    conn.close()


# =====================================
# SEARCH FUNCTIONS
# =====================================

def get_all_embeddings():

    conn = sqlite3.connect(DATABASE_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            photos.filename,
            photos.filepath,
            faces.face_image,
            faces.embedding
        FROM faces
        JOIN photos
        ON faces.photo_id = photos.id
    """)

    rows = cursor.fetchall()

    conn.close()

    faces = []

    for row in rows:

        faces.append({
            "original_photo": row[0],
            "filepath": row[1],
            "face_image": row[2],
            "embedding": np.array(json.loads(row[3]))
        })

    return faces
# =====================================
# EVENT SEARCH
# =====================================

def get_event_embeddings(event_name):

    conn = sqlite3.connect(DATABASE_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            photos.filename,
            photos.filepath,
            faces.face_image,
            faces.embedding
        FROM faces

        JOIN photos
        ON faces.photo_id = photos.id

        JOIN events
        ON photos.event_id = events.id

        WHERE LOWER(events.name) = LOWER(?)
        """,
        (event_name,)
    )

    rows = cursor.fetchall()

    print("Rows fetched from SQLite:", len(rows))

    for r in rows:
      print(r[0], r[2])   # filename, face_image

    conn.close()

    faces = []

    for row in rows:

        faces.append({
            "original_photo": row[0],
            "filepath": row[1],
            "face_image": row[2],
            "embedding": np.array(json.loads(row[3]))
        })

    return faces

def delete_event(event_name):

    conn = sqlite3.connect(DATABASE_PATH)

    cursor = conn.cursor()

    # Get event id
    cursor.execute(
        """
        SELECT id
        FROM events
        WHERE LOWER(name)=LOWER(?)
        """,
        (event_name,)
    )

    row = cursor.fetchone()

    if row is None:

        conn.close()

        return False

    event_id = row[0]

    # Delete faces
    cursor.execute(
        """
        DELETE FROM faces
        WHERE photo_id IN (
            SELECT id
            FROM photos
            WHERE event_id=?
        )
        """,
        (event_id,)
    )

    # Delete photos
    cursor.execute(
        """
        DELETE FROM photos
        WHERE event_id=?
        """,
        (event_id,)
    )

    # Delete event
    cursor.execute(
        """
        DELETE FROM events
        WHERE id=?
        """,
        (event_id,)
    )

    conn.commit()

    conn.close()

    return True