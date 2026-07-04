"use client";

import { useEffect, useState } from "react";
import API_URL from "@/lib/api";

export default function ManageEventsPage() {

  const [events, setEvents] = useState<any[]>([]);

  useEffect(() => {
    loadEvents();
  }, []);

  async function loadEvents() {

    const response = await fetch(
      `${API_URL}/events`
    );

    const data = await response.json();

    setEvents(data);
  }

  async function deleteEvent(eventName: string) {

    const confirmDelete = confirm(
      `Delete "${eventName}"?\n\nThis cannot be undone.`
    );

    if (!confirmDelete) return;

    const response = await fetch(
      `${API_URL}/delete-event?event_name=${encodeURIComponent(eventName)}`,
      {
        method: "DELETE",
      }
    );

    const data = await response.json();

    alert(data.message);

    loadEvents();
  }

  return (

    <main className="mx-auto max-w-5xl p-10">

      <h1 className="mb-8 text-4xl font-bold">
        Manage Events
      </h1>

      {events.length === 0 && (

        <p>No events found.</p>

      )}

      <div className="grid gap-6">

        {events.map((event) => (

          <div
            key={event.id}
            className="flex items-center justify-between rounded-xl border p-6 shadow"
          >

            <div>

              <h2 className="text-2xl font-bold">
                {event.name}
              </h2>

              <p className="text-gray-600">
                {event.description}
              </p>

            </div>

            <button
              onClick={() => deleteEvent(event.name)}
              className="rounded-lg bg-red-600 px-6 py-3 text-white hover:bg-red-700"
            >
              🗑 Delete Event
            </button>

          </div>

        ))}

      </div>

    </main>

  );

}