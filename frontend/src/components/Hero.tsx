export default function Hero() {
  return (
    <section className="mx-auto flex min-h-[85vh] max-w-7xl flex-col items-center justify-center px-6 text-center">

      <span className="rounded-full border border-gray-300 px-4 py-2 text-sm text-gray-600">
        AI Powered Event Photo Search
      </span>

      <h1 className="mt-8 text-6xl font-extrabold tracking-tight text-gray-900 md:text-7xl">
        Every Memory.
        <br />
        Instantly Found.
      </h1>

      <p className="mt-8 max-w-2xl text-xl leading-8 text-gray-600">
        Upload one selfie and let AI instantly find every photo
        you're in from your event.
      </p>

      <div className="mt-10 flex flex-wrap justify-center gap-4">

        <button className="rounded-full bg-black px-8 py-4 text-lg font-semibold text-white transition hover:scale-105 hover:bg-gray-800">
          Upload Selfie
        </button>

        <button className="rounded-full border border-gray-300 px-8 py-4 text-lg font-semibold transition hover:bg-gray-100">
          How It Works
        </button>

      </div>

    </section>
  );
}