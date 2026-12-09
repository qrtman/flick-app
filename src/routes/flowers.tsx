import { createFileRoute, Link } from "@tanstack/react-router";
import { useRef, useState } from "react";
import { Flower2, Camera, Droplets, Sun, Sparkles, Loader2, Bell, ArrowLeft } from "lucide-react";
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
        weekday: "short",
        day: "numeric",
        month: "short",
      })
    : null;

  return (
    <main className="space-y-4">
      <Link
        to="/living"
        className="inline-flex items-center gap-1 text-xs font-semibold text-muted-foreground hover:text-foreground"
      >
        <ArrowLeft className="size-3.5" /> Back to Flick Living
      </Link>

      <div>
        <h1 className="flex items-center gap-2 font-display text-2xl font-semibold">
          <Flower2 className="size-6 text-emerald-600" /> Flick Flowers
        </h1>
        <p className="text-xs text-muted-foreground">
          Optional lifestyle add-on · AI plant care &amp; watering schedule.
        </p>
      </div>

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
          className="flex w-full flex-col items-center justify-center gap-2 rounded-2xl border-2 border-dashed bg-card p-6 text-center transition hover:border-primary"
        >
          {photo ? (
            <img src={photo} alt="Your flower" className="max-h-40 rounded-xl object-cover" />
          ) : (
            <>
              <span className="grid size-12 place-items-center rounded-full bg-secondary">
                <Camera className="size-5 text-primary" />
              </span>
              <span className="text-xs font-semibold">Take or upload plant photo</span>
            </>
          )}
        </button>

        <div className="mt-2.5 flex flex-wrap gap-1.5">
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
              className="rounded-full bg-secondary px-2.5 py-1 text-[11px] font-medium hover:bg-primary hover:text-primary-foreground"
            >
              Try: {label}
            </button>
          ))}
        </div>

        {loading && (
          <p className="mt-3 flex items-center justify-center gap-2 text-xs text-muted-foreground">
            <Loader2 className="size-4 animate-spin" /> Identifying plant…
          </p>
        )}
        {error && (
          <p className="mt-3 rounded-xl bg-destructive/15 px-3 py-2 text-xs font-medium text-destructive">
            {error}
          </p>
        )}
      </div>

      {result && (
        <div className="space-y-3">
          <div className="rounded-2xl bg-primary p-4 text-primary-foreground">
            <p className="text-[11px] opacity-75">{result.latinName}</p>
            <h2 className="font-display text-xl font-semibold">{result.name}</h2>
            <div className="mt-3 flex items-start gap-2.5 rounded-xl bg-white/10 p-3 text-xs">
              <Droplets className="mt-0.5 size-4 shrink-0" />
              <div>
                <p className="font-semibold">Water every {result.wateringDays} days</p>
                <p className="opacity-80">{result.waterAmount}</p>
              </div>
            </div>
            <div className="mt-2 flex items-start gap-2.5 rounded-xl bg-white/10 p-3 text-xs">
              <Sun className="mt-0.5 size-4 shrink-0" />
              <p>{result.lightNeeds}</p>
            </div>
          </div>

          <div className="rounded-2xl border bg-card p-4">
            <p className="flex items-center gap-1.5 text-xs font-semibold">
              <Sparkles className="size-4 text-accent" /> Care tips
            </p>
            <ul className="mt-2 space-y-1.5 text-xs">
              {result.careTips.map((tip) => (
                <li key={tip} className="rounded-xl bg-secondary/75 px-3 py-2">
                  {tip}
                </li>
              ))}
            </ul>
          </div>

          <button
            onClick={() => setReminders((r) => [...r, result.name])}
            disabled={reminders.includes(result.name)}
            className="flex w-full items-center justify-center gap-1.5 rounded-xl bg-emerald-600 py-2.5 text-xs font-semibold text-white disabled:opacity-60"
          >
            <Bell className="size-3.5" />
            {reminders.includes(result.name)
              ? `Reminder active · Next ${nextWatering}`
              : "Enable watering reminders"}
          </button>
        </div>
      )}
    </main>
  );
}
