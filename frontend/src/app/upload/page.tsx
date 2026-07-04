"use client";

import { useEffect, useState } from "react";
import API_URL from "@/lib/api";

export default function UploadPage() {
  const [events, setEvents] = useState<any[]>([]);
  const [selectedEvent, setSelectedEvent] = useState("");
  const [files, setFiles] = useState<FileList | null>(null);
  const [loading, setLoading] = useState(false);

  // -----------------------------
  // Load Events
  // -----------------------------
  useEffect(() => {
    loadEvents();
  }, []);

  async function loadEvents() {
    try {
      const response = await fetch(
        `${API_URL}/events`
      );

      const data = await response.json();

      setEvents(data);

      if (data.length > 0) {
        setSelectedEvent(data[0].name);
      }
    } catch (err) {
      console.error(err);
    }
  }

  // -----------------------------
  // Upload Photos
  // -----------------------------
  async function uploadPhotos() {
    if (!selectedEvent) {
      alert("Please select an event.");
      return;
    }

    if (!files) {
      alert("Please select photos first.");
      return;
    }

    setLoading(true);

    const formData = new FormData();

    formData.append("event_name", selectedEvent);

    for (let i = 0; i < files.length; i++) {
      formData.append("photos", files[i]);
    }

    try {
      const response = await fetch(
        `${API_URL}/upload-photos`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      alert(data.message);
    } catch (error) {
      console.error(error);
      alert("Upload failed.");
    }

    setLoading(false);
  }

  return (
    <main className="mx-auto max-w-4xl p-10">

      <h1 className="mb-8 text-4xl font-bold">
        Upload Event Photos
      </h1>

      {/* Event Selection */}

      <label className="mb-2 block font-semibold">
        Select Event
      </label>

      <select
        value={selectedEvent}
        onChange={(e) =>
          setSelectedEvent(e.target.value)
        }
        className="mb-6 w-full rounded-lg border p-3"
      >
        {events.map((event) => (
          <option
            key={event.id}
            value={event.name}
          >
            {event.name}
          </option>
        ))}
      </select>

      {/* Photos */}

      <label className="mb-2 block font-semibold">
        Choose Photos
      </label>

      <input
        type="file"
        multiple
        accept="image/*"
        onChange={(e) => setFiles(e.target.files)}
      />

      <br />
      <br />

      <button
        onClick={uploadPhotos}
        disabled={loading}
        className="rounded-lg bg-black px-6 py-3 text-white"
      >
        {loading ? "Uploading..." : "Upload Photos"}
      </button>

      {files && (
        <p className="mt-4 text-gray-600">
          {files.length} photo(s) selected.
        </p>
      )}
    </main>
  );
}