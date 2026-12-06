import { createFileRoute } from "@tanstack/react-router";
import { useRef, useState } from "react";
import { Flower2, Camera, Droplets, Sun, Sparkles, Loader2, Bell } from "lucide-react";
import { identifyImage, type FlowerResult } from "../lib/identify";

export const Route = createFileRoute("/flowers")({
  component: Flowers,
});

function Flowers() {
  const [photo, setPhoto] = useState<string | null>(null);
  const [result, setResult] = useState<FlowerResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [reminders, setReminders] = useState<string[]>([]);
  const fileRef = useRef<HTMLInputElement>(null);

  const analyze = async (opts: { image?: string; fileName?: string }) => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = (await identifyImage({
        kind: "flower",
        image: opts.image,
        fileName: opts.fileName,
      })) as FlowerResult;
      setResult(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  const onFile = (file: File) => {
    const reader = new FileReader();
    reader.onload = () => {
      const dataUrl = reader.result as string;
      setPhoto(dataUrl);
      void analyze({ image: dataUrl, fileName: file.name });
    };
    reader.readAsDataURL(file);
  };

  const nextWatering = result
    ? new Date(Date.now() + result.wateringDays * 86400000).toLocaleDateString("en-GB", {
        weekday: "long",
        day: "numeric",
        month: "long",
      })
    : null;

  return (
    <main className="mx-auto max-w-4xl px-5 py-12">
      <h1 className="flex items-center gap-3 font-display text-5xl font-semibold">
        <Flower2 className="size-10 text-brand" /> Flick Flowers
      </h1>
      <p className="mt-3 max-w-xl text-muted-foreground">
        Photograph your plant and the AI will identify the species, tell you how often to water it,
        and share tailored care tips.
      </p>

      <div className="mt-10 grid gap-6 md:grid-cols-2">
        <div>
          <input
            ref={fileRef}
            type="file"
            accept="image/*"
            capture="environment"
            className="hidden"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) onFile(f);
            }}
          />
          <button
            onClick={() => fileRef.current?.click()}
            disabled={loading}
            className="flex w-full flex-col items-center justify-center gap-3 rounded-3xl border-2 border-dashed bg-card p-10 text-center transition hover:border-primary"
          >
            {photo ? (
              <img src={photo} alt="Your flower" className="max-h-64 rounded-2xl object-cover" />
            ) : (
              <>
                <span className="grid size-16 place-items-center rounded-full bg-secondary">
                  <Camera className="size-7 text-primary" />
                </span>
                <span className="font-semibold">Take or upload a photo</span>
                <span className="text-sm text-muted-foreground">
                  Point the camera at your plant
                </span>
              </>
            )}
            {photo && <span className="text-sm font-medium text-primary">Choose a different photo</span>}
          </button>

          <div className="mt-3 flex flex-wrap gap-2">
            {(
              [
                ["Monstera", "monstera.jpg"],
                ["Moth Orchid", "orchid.jpg"],
                ["Peace Lily", "peace-lily.jpg"],
              ] as const
            ).map(([label, sample]) => (
              <button
                key={sample}
                type="button"
                onClick={() => {
                  setPhoto(null);
                  void analyze({ fileName: sample });
                }}
                className="rounded-full bg-secondary px-3 py-1.5 text-xs font-medium hover:bg-primary hover:text-primary-foreground"
              >
                Try: {label}
              </button>
            ))}
          </div>

          {loading && (
            <p className="mt-4 flex items-center justify-center gap-2 text-sm font-medium text-muted-foreground">
              <Loader2 className="size-4 animate-spin" /> AI is analyzing the photo…
            </p>
          )}
          {error && (
            <p className="mt-4 rounded-xl bg-destructive/15 px-4 py-3 text-sm font-medium text-destructive">
              {error}
            </p>
          )}
        </div>

        {result && (
          <div className="space-y-4">
            <div className="rounded-3xl bg-primary p-6 text-primary-foreground">
              <p className="text-sm opacity-70">{result.latinName}</p>
              <h2 className="font-display text-3xl font-semibold">{result.name}</h2>
              <div className="mt-4 flex items-center gap-3 rounded-2xl bg-primary-foreground/10 p-4">
                <Droplets className="size-6 shrink-0" />
                <div>
                  <p className="font-semibold">Water every {result.wateringDays} days</p>
                  <p className="text-sm opacity-80">{result.waterAmount}</p>
                </div>
              </div>
              <div className="mt-3 flex items-center gap-3 rounded-2xl bg-primary-foreground/10 p-4">
                <Sun className="size-6 shrink-0" />
                <p className="text-sm">{result.lightNeeds}</p>
              </div>
            </div>

            <div className="rounded-3xl border bg-card p-6">
              <p className="flex items-center gap-2 font-semibold">
                <Sparkles className="size-5 text-accent" /> Care tips
              </p>
              <ul className="mt-3 space-y-2 text-sm">
                {result.careTips.map((tip) => (
                  <li key={tip} className="rounded-xl bg-secondary px-4 py-2.5">
                    {tip}
                  </li>
                ))}
              </ul>
            </div>

            <button
              onClick={() => setReminders((r) => [...r, result.name])}
              disabled={reminders.includes(result.name)}
              className="flex w-full items-center justify-center gap-2 rounded-full bg-brand py-3 font-semibold text-brand-foreground disabled:opacity-60"
            >
              <Bell className="size-4" />
              {reminders.includes(result.name)
                ? `Reminder active – next watering ${nextWatering}`
                : "Turn on watering reminders"}
            </button>
          </div>
        )}
      </div>

      {reminders.length > 0 && (
        <section className="mt-8 rounded-3xl border bg-card p-6">
          <h2 className="font-semibold">Your plants with reminders</h2>
          <div className="mt-3 flex flex-wrap gap-2">
            {reminders.map((r) => (
              <span
                key={r}
                className="flex items-center gap-2 rounded-full bg-brand/20 px-4 py-2 text-sm font-medium"
              >
                <Flower2 className="size-4 text-brand" /> {r}
              </span>
            ))}
          </div>
        </section>
      )}
    </main>
  );
}
