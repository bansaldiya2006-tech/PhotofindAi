"use client";

import { useEffect, useState } from "react";
import API_URL from "@/lib/api";

export default function UploadZipPage() {
  const [events, setEvents] = useState<any[]>([]);
  const [selectedEvent, setSelectedEvent] = useState("");
  const [zipFile, setZipFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadEvents();
  }, []);

  async function loadEvents() {
    const response = await fetch(
      `${API_URL}/events`
    );

    const data = await response.json();

    setEvents(data);

    if (data.length > 0) {
      setSelectedEvent(data[0].name);
    }
  }

  async function uploadZip() {

    if (!selectedEvent) {
      alert("Please select an event.");
      return;
    }

    if (!zipFile) {
      alert("Please choose a ZIP file.");
      return;
    }

    const formData = new FormData();

    formData.append("event_name", selectedEvent);
    formData.append("zip_file", zipFile);

    setLoading(true);

    try {

      const response = await fetch(
        `${API_URL}/upload-zip`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      alert(data.message);

    } catch (err) {

      console.error(err);

      alert("Upload failed.");

    }

    setLoading(false);
  }

  return (
    <main className="mx-auto max-w-3xl p-10">

      <h1 className="mb-8 text-4xl font-bold">
        Upload ZIP
      </h1>

      <label className="mb-2 block font-semibold">
        Select Event
      </label>

      <select
        className="mb-6 w-full rounded-lg border p-3"
        value={selectedEvent}
        onChange={(e) =>
          setSelectedEvent(e.target.value)
        }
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

      <label className="mb-2 block font-semibold">
        Select ZIP File
      </label>

      <input
        type="file"
        accept=".zip"
        onChange={(e) =>
          setZipFile(
            e.target.files
              ? e.target.files[0]
              : null
          )
        }
      />

      <br />
      <br />

      <button
        onClick={uploadZip}
        disabled={loading}
        className="rounded-lg bg-black px-6 py-3 text-white"
      >
        {loading
          ? "Uploading..."
          : "Upload ZIP"}
      </button>

    </main>
  );
}