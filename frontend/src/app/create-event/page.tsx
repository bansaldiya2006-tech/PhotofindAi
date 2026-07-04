"use client";

import { useState } from "react";

export default function CreateEvent() {
  const [eventName, setEventName] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleCreate() {

    if (!eventName.trim()) {
      alert("Please enter an event name.");
      return;
    }

    setLoading(true);

    try {

      const response = await fetch(
        "http://127.0.0.1:8000/create-event",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            name: eventName,
            description,
          }),
        }
      );

      const data = await response.json();

      alert(data.message);

      if (data.success) {
        setEventName("");
        setDescription("");
      }

    } catch (err) {

      console.error(err);

      alert("Failed to create event.");

    }

    setLoading(false);
  }

  return (
    <main className="mx-auto max-w-3xl p-12">

      <h1 className="mb-8 text-4xl font-bold">
        Create Event
      </h1>

      <div className="space-y-6">

        <div>

          <label className="mb-2 block font-semibold">
            Event Name
          </label>

          <input
            type="text"
            value={eventName}
            onChange={(e) => setEventName(e.target.value)}
            placeholder="Example: Diya Wedding"
            className="w-full rounded-lg border p-3"
          />

        </div>

        <div>

          <label className="mb-2 block font-semibold">
            Event Description
          </label>

          <textarea
            rows={4}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full rounded-lg border p-3"
            placeholder="Birthday celebration, wedding reception, farewell..."
          />

        </div>

        <button
          onClick={handleCreate}
          disabled={loading}
          className="rounded-lg bg-black px-6 py-3 text-white disabled:bg-gray-500"
        >
          {loading ? "Creating..." : "Create Event"}
        </button>

      </div>

    </main>
  );
}