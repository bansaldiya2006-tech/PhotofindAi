export default function Features() {
  const features = [
    {
      title: "AI Face Recognition",
      description:
        "Find every photo you're in by uploading just one selfie.",
      icon: "🤖",
    },
    {
      title: "Private Galleries",
      description:
        "Only the matching photos are shown to each guest.",
      icon: "🔒",
    },
    {
      title: "HD Downloads",
      description:
        "Download your original high-quality event photos.",
      icon: "⬇️",
    },
  ];

  return (
    <section className="bg-gray-50 py-24">
      <div className="mx-auto max-w-7xl px-6">
        <h2 className="mb-16 text-center text-4xl font-bold text-gray-900">
          Why PhotoFind AI?
        </h2>

        <div className="grid gap-8 md:grid-cols-3">
          {features.map((feature) => (
            <div
              key={feature.title}
              className="rounded-3xl bg-white p-8 shadow-sm transition hover:-translate-y-2 hover:shadow-xl"
            >
              <div className="mb-6 text-5xl">
                {feature.icon}
              </div>

              <h3 className="mb-4 text-2xl font-bold">
                {feature.title}
              </h3>

              <p className="leading-7 text-gray-600">
                {feature.description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}