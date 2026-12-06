import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import {
  Recycle,
  Megaphone,
  Wrench,
  Bike,
  Lock,
  LockOpen,
  Nfc,
  ScanSearch,
  Apple,
  Plus,
  Trash2,
  Camera,
  Loader2,
} from "lucide-react";
import { identifyImage, type WasteResult } from "../lib/identify";

export const Route = createFileRoute("/living")({
  component: Living,
});

const SLOTS = ["07–10", "10–13", "13–16", "16–19", "19–22"];
const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

function daysFromToday(offset: number): string {
  const d = new Date();
  d.setDate(d.getDate() + offset);
  return d.toISOString().slice(0, 10);
}

function Living() {
  const [room, setRoom] = useState("Laundry 1");
  const [booked, setBooked] = useState<Record<string, boolean>>({
    "Laundry 1-Tue-16–19": true,
    "Rooftop Terrace-Sat-16–19": true,
  });
  const [mine, setMine] = useState<string | null>(null);
  const [locked, setLocked] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [issues, setIssues] = useState([
    { t: "Leaking tap in the kitchen", s: "Technician booked Wed" },
  ]);
  const [issue, setIssue] = useState("");
  const [wastePhoto, setWastePhoto] = useState<string | null>(null);
  const [wasteResult, setWasteResult] = useState<WasteResult | null>(null);
  const [wasteLoading, setWasteLoading] = useState(false);
  const [wasteError, setWasteError] = useState<string | null>(null);
  const [foods, setFoods] = useState(() => [
    { name: "Chicken fillet", date: daysFromToday(1) },
    { name: "Fresh milk", date: daysFromToday(3) },
    { name: "Greek yoghurt", date: daysFromToday(6) },
  ]);
  const [foodName, setFoodName] = useState("");
  const [foodDate, setFoodDate] = useState("");

  const runWasteScan = async (opts: { image?: string; fileName?: string }) => {
    setWasteLoading(true);
    setWasteError(null);
    setWasteResult(null);
    try {
      const result = (await identifyImage({
        kind: "waste",
        image: opts.image,
        fileName: opts.fileName,
      })) as WasteResult;
      setWasteResult(result);
    } catch (e) {
      setWasteError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setWasteLoading(false);
    }
  };

  const scanWaste = (file: File) => {
    const reader = new FileReader();
    reader.onload = async () => {
      const dataUrl = reader.result as string;
      setWastePhoto(dataUrl);
      await runWasteScan({ image: dataUrl, fileName: file.name });
    };
    reader.readAsDataURL(file);
  };

  const daysLeft = (date: string) => {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const target = new Date(`${date}T00:00:00`);
    return Math.round((target.getTime() - today.getTime()) / 86400000);
  };

  const toggleLock = () => {
    setScanning(true);
    setTimeout(() => {
      setLocked((l) => !l);
      setScanning(false);
    }, 1200);
  };

  const book = (key: string) => {
    if (booked[key] && key !== mine) return;
    setBooked((b) => {
      const n = { ...b };
      if (mine) delete n[mine];
      if (key !== mine) n[key] = true;
      return n;
    });
    setMine(key === mine ? null : key);
  };

  return (
    <main className="mx-auto max-w-6xl px-5 py-12">
      <h1 className="font-display text-5xl font-semibold">Flick Living</h1>
      <p className="mt-3 max-w-xl text-muted-foreground">
        Everything everyday in your building, in one place.
      </p>
      <div className="mt-10 grid gap-6 md:grid-cols-3">
        <Card icon={Recycle} title="Waste collection">
          {(
            [
              ["Organic (Brown bin)", "Tonight 21:00"],
              ["Plastic & cans (Yellow bin)", "Tomorrow"],
              ["Paper & cardboard (Blue bin)", "Friday"],
            ] as const
          ).map(([a, b]) => (
            <Row key={a} a={a} b={b} />
          ))}
        </Card>
        <Card icon={Megaphone} title="Announcements">
          <Row a="Water shut off" b="Thu 9–12, Building A" />
          <Row a="Community roof-terrace meetup" b="Dec 13 at 6 pm" />
          <Row a="New NFC bike room ready" b="From Jan 1" />
        </Card>
        <div
          className={`flex flex-col items-center justify-center rounded-3xl p-6 text-center transition-colors ${
            locked ? "bg-primary text-primary-foreground" : "bg-accent text-accent-foreground"
          }`}
        >
          <div className="flex items-center gap-2 self-start font-semibold">
            <Bike className="size-5" />
            Bike room B
          </div>
          <button
            onClick={toggleLock}
            disabled={scanning}
            aria-label={locked ? "Unlock" : "Lock"}
            className={`my-6 grid size-32 place-items-center rounded-full border-4 border-current/30 ${scanning ? "animate-pulse" : ""}`}
          >
            {scanning ? (
              <Nfc className="size-12" />
            ) : locked ? (
              <Lock className="size-12" />
            ) : (
              <LockOpen className="size-12" />
            )}
          </button>
          <p className="font-semibold">
            {scanning
              ? "Hold your phone near the NFC reader…"
              : locked
                ? "Locked – tap to unlock"
                : "Unlocked – tap to lock"}
          </p>
          <p className="mt-1 text-xs opacity-70">NFC lock demo</p>
        </div>
      </div>

      <section className="mt-6 rounded-3xl border bg-card p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-xl font-semibold">Bookings</h2>
          <div className="flex flex-wrap gap-2">
            {["Laundry 1", "Rooftop Terrace", "Co-working Room", "Community Room"].map((r) => (
              <button
                key={r}
                onClick={() => setRoom(r)}
                className={`rounded-full px-3 py-1.5 text-sm font-medium ${room === r ? "bg-primary text-primary-foreground" : "bg-secondary"}`}
              >
                {r}
              </button>
            ))}
          </div>
        </div>
        <div className="mt-5 overflow-x-auto">
          <div className="grid min-w-[600px] grid-cols-[60px_repeat(7,1fr)] gap-1.5 text-sm">
            <div />
            {DAYS.map((d) => (
              <div key={d} className="text-center font-semibold">
                {d}
              </div>
            ))}
            {SLOTS.map((s) => [
              <div key={s} className="self-center text-muted-foreground">
                {s}
              </div>,
              ...DAYS.map((d) => {
                const k = `${room}-${d}-${s}`;
                const m = k === mine;
                const b = booked[k];
                return (
                  <button
                    key={k}
                    onClick={() => book(k)}
                    className={`h-10 rounded-lg text-xs font-semibold ${
                      m
                        ? "bg-accent text-accent-foreground"
                        : b
                          ? "cursor-not-allowed bg-muted text-muted-foreground"
                          : "bg-secondary hover:bg-primary hover:text-primary-foreground"
                    }`}
                  >
                    {m ? "Yours" : b ? "Taken" : ""}
                  </button>
                );
              }),
            ])}
          </div>
        </div>
      </section>

      <section className="mt-6 grid gap-6 md:grid-cols-2">
        <Card icon={ScanSearch} title="Scan waste with AI">
          <label className="flex cursor-pointer flex-col items-center gap-2 rounded-2xl border-2 border-dashed p-5 text-center transition hover:border-primary">
            <input
              type="file"
              accept="image/*"
              capture="environment"
              className="hidden"
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) scanWaste(f);
              }}
            />
            {wastePhoto ? (
              <img src={wastePhoto} alt="Scanned item" className="max-h-32 rounded-xl object-cover" />
            ) : (
              <>
                <Camera className="size-7 text-primary" />
                <span className="text-sm font-semibold">Take or upload a photo of the item</span>
                <span className="text-xs text-muted-foreground">
                  e.g. plastic bottle, cardboard box, or glass jar
                </span>
              </>
            )}
          </label>
          <div className="flex flex-wrap gap-2 pt-1">
            {(
              [
                ["Plastic bottle", "bottle.jpg"],
                ["Cardboard box", "cardboard.jpg"],
                ["Glass jar", "glass.jpg"],
              ] as const
            ).map(([label, sample]) => (
              <button
                key={sample}
                type="button"
                onClick={() => {
                  setWastePhoto(null);
                  void runWasteScan({ fileName: sample });
                }}
                className="rounded-full bg-secondary px-3 py-1 text-xs font-medium hover:bg-primary hover:text-primary-foreground"
              >
                Try: {label}
              </button>
            ))}
          </div>
          {wasteLoading && (
            <p className="flex items-center justify-center gap-2 text-sm text-muted-foreground">
              <Loader2 className="size-4 animate-spin" /> AI is analyzing…
            </p>
          )}
          {wasteError && (
            <p className="rounded-xl bg-destructive/15 px-4 py-3 text-sm font-medium text-destructive">
              {wasteError}
            </p>
          )}
          {wasteResult && (
            <div className="rounded-xl bg-brand/20 px-4 py-3 text-sm">
              <p className="font-semibold">
                {wasteResult.item} → {wasteResult.category}
              </p>
              <p className="mt-1">{wasteResult.bin}</p>
              <p className="mt-1 text-muted-foreground">{wasteResult.instructions}</p>
            </div>
          )}
        </Card>
        <Card icon={Apple} title="Best-before reminders">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (foodName.trim() && foodDate) {
                setFoods((f) => [...f, { name: foodName, date: foodDate }]);
                setFoodName("");
                setFoodDate("");
              }
            }}
            className="flex gap-2"
          >
            <input
              value={foodName}
              onChange={(e) => setFoodName(e.target.value)}
              placeholder="Item"
              className="flex-1 rounded-xl border bg-background px-4 py-2"
            />
            <input
              type="date"
              value={foodDate}
              onChange={(e) => setFoodDate(e.target.value)}
              className="rounded-xl border bg-background px-3 py-2"
            />
            <button
              aria-label="Add"
              className="rounded-full bg-brand px-4 font-semibold text-brand-foreground"
            >
              <Plus className="size-4" />
            </button>
          </form>
          {[...foods]
            .sort((a, b) => a.date.localeCompare(b.date))
            .map((f, i) => {
              const d = daysLeft(f.date);
              return (
                <div
                  key={`${f.name}-${f.date}-${i}`}
                  className="flex items-center justify-between gap-3 rounded-xl bg-secondary px-4 py-2.5 text-sm"
                >
                  <span className="font-medium">{f.name}</span>
                  <span
                    className={`flex items-center gap-2 ${
                      d <= 1
                        ? "font-semibold text-destructive"
                        : d <= 3
                          ? "font-semibold text-accent"
                          : "text-muted-foreground"
                    }`}
                  >
                    {d < 0
                      ? "Expired"
                      : d === 0
                        ? "Today!"
                        : d === 1
                          ? "1 day left"
                          : `${d} days left`}
                    <button
                      aria-label={`Remove ${f.name}`}
                      onClick={() => setFoods((x) => x.filter((item) => item !== f))}
                      className="text-muted-foreground hover:text-destructive"
                    >
                      <Trash2 className="size-4" />
                    </button>
                  </span>
                </div>
              );
            })}
        </Card>
      </section>

      <section className="mt-6">
        <Card icon={Wrench} title="Maintenance report">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (issue.trim()) {
                setIssues([{ t: issue, s: "Received" }, ...issues]);
                setIssue("");
              }
            }}
            className="mb-3 flex gap-2"
          >
            <input
              value={issue}
              onChange={(e) => setIssue(e.target.value)}
              placeholder="What's wrong?"
              className="flex-1 rounded-xl border bg-background px-4 py-2"
            />
            <button className="rounded-full bg-accent px-5 font-semibold text-accent-foreground">
              Report
            </button>
          </form>
          {issues.map((i, n) => (
            <Row key={n} a={i.t} b={i.s} />
          ))}
        </Card>
      </section>
    </main>
  );
}

function Card({
  icon: I,
  title,
  children,
}: {
  icon: typeof Bike;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div className="rounded-3xl border bg-card p-6">
      <div className="mb-4 flex items-center gap-2 font-semibold">
        <I className="size-5 text-accent" />
        {title}
      </div>
      <div className="space-y-2">{children}</div>
    </div>
  );
}

function Row({ a, b }: { a: string; b: string }) {
  return (
    <div className="flex justify-between gap-3 rounded-xl bg-secondary px-4 py-2.5 text-sm">
      <span className="font-medium">{a}</span>
      <span className="text-muted-foreground">{b}</span>
    </div>
  );
}
