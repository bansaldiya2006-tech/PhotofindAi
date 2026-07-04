"use client";

import { useEffect, useState } from "react";

export default function ImportDrivePage() {
  const [events, setEvents] = useState<any[]>([]);
  const [selectedEvent, setSelectedEvent] = useState("");
  const [driveLink, setDriveLink] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadEvents();
  }, []);

  async function loadEvents() {
    const response = await fetch("http://127.0.0.1:8000/events");
    const data = await response.json();

    setEvents(data);

    if (data.length > 0) {
      setSelectedEvent(data[0].name);
    }
  }

  async function importPhotos() {
    if (!selectedEvent) {
      alert("Please select an event.");
      return;
    }

    if (!driveLink) {
      alert("Please paste a Google Drive folder link.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/import-drive",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            event_name: selectedEvent,
            drive_link: driveLink,
          }),
        }
      );

      const data = await response.json();

      alert(data.message);
    } catch (err) {
      console.error(err);
      alert("Import failed.");
    }

    setLoading(false);
  }

  return (
    <main className="mx-auto max-w-3xl p-10">

      <h1 className="mb-8 text-4xl font-bold">
        Import Google Drive Photos
      </h1>

      <label className="mb-2 block font-semibold">
        Select Event
      </label>

      <select
        value={selectedEvent}
        onChange={(e) => setSelectedEvent(e.target.value)}
        className="mb-6 w-full rounded-lg border p-3"
      >
        {events.map((event) => (
          <option key={event.id} value={event.name}>
            {event.name}
          </option>
        ))}
      </select>

      <label className="mb-2 block font-semibold">
        Google Drive Folder Link
      </label>

      <input
        type="text"
        value={driveLink}
        onChange={(e) => setDriveLink(e.target.value)}
        placeholder="Paste Google Drive folder link"
        className="mb-6 w-full rounded-lg border p-3"
      />

      <button
        onClick={importPhotos}
        disabled={loading}
        className="rounded-lg bg-black px-6 py-3 text-white"
      >
        {loading ? "Importing..." : "Import Photos"}
      </button>

    </main>
  );
}