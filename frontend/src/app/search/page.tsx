"use client";

import { useState, useRef } from "react";
import Webcam from "react-webcam";
import API_URL from "@/lib/api";

export default function SearchPage() {
  const [eventName, setEventName] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [matches, setMatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const webcamRef = useRef<Webcam>(null);

  const [cameraOn, setCameraOn] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);

  const downloadAll = async () => {
    if (matches.length === 0) {
      alert("No photos to download.");
      return;
    }

    try {
      const response = await fetch(`${API_URL}/download-all`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(matches.map((m) => m.filepath)),
      });

      const blob = await response.blob();

      const url = window.URL.createObjectURL(blob);

      const link = document.createElement("a");

      link.href = url;
      link.download = "matched_photos.zip";

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error(err);
      alert("Download failed.");
    }
  };

  function captureSelfie() {
    if (!webcamRef.current) return;

    const imageSrc = webcamRef.current.getScreenshot();

    if (!imageSrc) return;

    setPreview(imageSrc);

    fetch(imageSrc)
      .then((r) => r.blob())
      .then((blob) => {
        const selfie = new File([blob], "selfie.jpg", {
          type: "image/jpeg",
        });

        setFile(selfie);
        setCameraOn(false);
      });
  }

  async function searchFace() {
    if (!eventName) {
      alert("Please enter an event name.");
      return;
    }

    if (!file) {
      alert("Please upload or capture a selfie.");
      return;
    }

    setLoading(true);
    setMatches([]);

    const formData = new FormData();
    formData.append("event_name", eventName);
    formData.append("selfie", file);

    try {
      const response = await fetch(`${API_URL}/search-face`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      console.log("Backend Response:", data);

      if (data.success) {
        setMatches(data.matches ?? []);
      } else {
        alert(data.message || "Search failed");
      }
    } catch (err) {
      console.error(err);
      alert("Search failed.");
    }

    setLoading(false);
  }

  return (
    <main className="mx-auto max-w-6xl p-10">
      <h1 className="mb-8 text-4xl font-bold">
        Search by Selfie
      </h1>

      <input
        type="text"
        placeholder="Enter Event Name"
        value={eventName}
        onChange={(e) => setEventName(e.target.value)}
        className="mb-6 w-full rounded-lg border p-3"
      />

      <button
        onClick={() => setCameraOn(!cameraOn)}
        className="mb-4 rounded-lg bg-blue-600 px-6 py-3 text-white"
      >
        {cameraOn ? "Close Camera" : "📷 Open Camera"}
      </button>

      {cameraOn && (
        <div className="mb-6">
          <Webcam
            ref={webcamRef}
            audio={false}
            screenshotFormat="image/jpeg"
            width={500}
            className="rounded-lg border"
          />

          <br />

          <button
            onClick={captureSelfie}
            className="rounded-lg bg-green-600 px-6 py-3 text-white"
          >
            📸 Take Selfie
          </button>
        </div>
      )}

      <hr className="my-8" />

      <h2 className="mb-3 text-xl font-semibold">
        Or Upload a Photo
      </h2>

      <input
        type="file"
        accept="image/*"
        onChange={(e) => {
          if (!e.target.files) return;

          const selected = e.target.files[0];

          setFile(selected);
          setPreview(URL.createObjectURL(selected));
        }}
      />

      {preview && (
        <div className="mt-8">
          <h2 className="mb-3 text-xl font-semibold">
            Selfie Preview
          </h2>

          <img
            src={preview}
            alt="Preview"
            className="h-80 rounded-lg border"
          />

          <br />

          <button
            onClick={() => {
              setPreview(null);
              setFile(null);
            }}
            className="mt-4 rounded-lg bg-red-600 px-5 py-2 text-white"
          >
            Retake
          </button>
        </div>
      )}

      <br />

      <button
        onClick={searchFace}
        disabled={loading}
        className="rounded-lg bg-black px-8 py-3 text-white"
      >
        {loading ? "Searching..." : "Search"}
      </button>

      {matches.length > 0 && (
        <div className="mt-10 mb-6 flex justify-end">
          <button
            onClick={downloadAll}
            className="rounded-lg bg-green-600 px-6 py-3 font-semibold text-white hover:bg-green-700"
          >
            ⬇️ Download All Photos
          </button>
        </div>
      )}

      <div className="mt-12 grid grid-cols-1 gap-6 md:grid-cols-3">
        {matches.map((match) => (
          <div
            key={match.original_photo}
            className="rounded-xl border bg-white p-4 shadow hover:shadow-lg"
          >
            <img
              src={match.image_url}
              alt={match.original_photo}
              className="h-64 w-full rounded-lg object-cover"
              onError={(e) => {
                console.log("Broken image:", match.image_url);
                (e.target as HTMLImageElement).src =
                  "https://placehold.co/400x300?text=Image+Not+Found";
              }}
            />

            <h2 className="mt-4 text-lg font-bold">
              {match.original_photo}
            </h2>

            <p className="mt-1 text-gray-600">
              Similarity: {(match.similarity * 100).toFixed(1)}%
            </p>

            <a
              href={`${API_URL}/download-photo?path=${encodeURIComponent(
                match.filepath
              )}`}
              className="mt-4 block rounded-lg bg-blue-600 px-4 py-3 text-center font-semibold text-white hover:bg-blue-700"
            >
              ⬇️ Download Photo
            </a>
          </div>
        ))}
      </div>
    </main>
  );
}