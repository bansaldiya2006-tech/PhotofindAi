export default function Navbar() {
  return (
    <nav className="w-full border-b border-gray-200 bg-white">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-8 py-5">
        <h1 className="text-2xl font-bold text-gray-900">
          📸 PhotoFind AI
        </h1>

        <a
          href="/create-event"
          className="rounded-full bg-black px-6 py-3 text-white transition hover:bg-gray-800"
        >
          Create Event
        </a>
      </div>
    </nav>
  );
}