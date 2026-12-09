import { createFileRoute, Link } from "@tanstack/react-router";
import { useState } from "react";
import {
  Recycle,
  Megaphone,
  Wrench,
  ScanSearch,
  Apple,
  Plus,
  Trash2,
  Camera,
  Loader2,
  CheckCircle2,
  CalendarDays,
  Building2,
  Flower2,
  ChevronRight,
} from "lucide-react";
import { identifyImage, type WasteResult } from "../lib/identify";
import { useFlick } from "../lib/flickData";

export const Route = createFileRoute("/living")({
  component: Living,
});

const SLOTS = ["07–10", "10–13", "13–16", "16–19", "19–22"];
const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const ROOMS = ["Laundry 1", "Rooftop Terrace", "Co-working", "Community"];

type SubTab = "eco" | "bookings" | "building";

function binColorClass(binText: string): string {
  const lower = binText.toLowerCase();
  if (lower.includes("yellow")) return "bg-yellow-100 text-yellow-950 border-yellow-300";
  if (lower.includes("blue")) return "bg-sky-100 text-sky-950 border-sky-300";
  if (lower.includes("green")) return "bg-emerald-100 text-emerald-950 border-emerald-300";
  if (lower.includes("brown")) return "bg-amber-100 text-amber-950 border-amber-400";
  return "bg-secondary text-foreground border-border";
}

function Living() {
  const { foods, addFood, removeFood, markFoodSaved, incrementScans } = useFlick();

  const [tab, setTab] = useState<SubTab>("eco");
  const [room, setRoom] = useState("Laundry 1");
  const [selectedDay, setSelectedDay] = useState("Wed");
  const [booked, setBooked] = useState<Record<string, boolean>>({
    "Laundry 1-Tue-16–19": true,
    "Laundry 1-Wed-10–13": true,
    "Rooftop Terrace-Sat-16–19": true,
  });
  const [mine, setMine] = useState<string | null>(null);

  const [issues, setIssues] = useState([
    { t: "Leaking tap in the kitchen", s: "Technician booked Wed" },
  ]);
  const [issue, setIssue] = useState("");

  const [wastePhoto, setWastePhoto] = useState<string | null>(null);
  const [wasteResult, setWasteResult] = useState<WasteResult | null>(null);
  const [wasteLoading, setWasteLoading] = useState(false);
  const [wasteError, setWasteError] = useState<string | null>(null);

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
      incrementScans();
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
    <main className="space-y-4">
      <div>
        <h1 className="font-display text-2xl font-semibold">Flick Living</h1>
        <p className="text-xs text-muted-foreground">
          Daily eco-tools, shared bookings, and building notices.
        </p>
      </div>

      {/* Clean 3-part segmented control */}
      <div className="grid grid-cols-3 gap-1 rounded-2xl border bg-card p-1">
        {(
          [
            ["eco", "Eco & Waste", Recycle],
            ["bookings", "Bookings", CalendarDays],
            ["building", "Building", Building2],
          ] as const
        ).map(([id, label, Icon]) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            className={`flex items-center justify-center gap-1.5 rounded-xl py-2 text-xs font-semibold transition ${
              tab === id
                ? "bg-primary text-primary-foreground"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <Icon className="size-3.5" />
            {label}
          </button>
        ))}
      </div>

      {/* SUB-TAB 1: ECO & WASTE */}
      {tab === "eco" && (
        <div className="space-y-4">
          <section className="rounded-2xl border bg-card p-4">
            <h2 className="flex items-center gap-2 text-sm font-semibold">
              <ScanSearch className="size-4 text-primary" /> AI Spanish Waste Scanner
            </h2>
            <label className="mt-3 flex cursor-pointer flex-col items-center gap-1.5 rounded-xl border-2 border-dashed p-4 text-center transition hover:border-primary">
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
                <img src={wastePhoto} alt="Scanned item" className="max-h-28 rounded-lg object-cover" />
              ) : (
                <>
                  <Camera className="size-6 text-primary" />
                  <span className="text-xs font-semibold">Take or upload item photo</span>
                  <span className="text-[11px] text-muted-foreground">
                    Maps to Spanish municipal bins (Yellow · Blue · Green · Brown)
                  </span>
                </>
              )}
            </label>

            <div className="mt-2.5 flex flex-wrap gap-1.5">
              {(
                [
                  ["Plastic bottle", "bottle.jpg"],
                  ["Cardboard box", "cardboard.jpg"],
                  ["Glass jar", "glass.jpg"],
                  ["Food scraps", "organic.jpg"],
                ] as const
              ).map(([label, sample]) => (
                <button
                  key={sample}
                  type="button"
                  onClick={() => {
                    setWastePhoto(null);
                    void runWasteScan({ fileName: sample });
                  }}
                  className="rounded-full bg-secondary px-2.5 py-1 text-[11px] font-medium hover:bg-primary hover:text-primary-foreground"
                >
                  Try: {label}
                </button>
              ))}
            </div>

            {wasteLoading && (
              <p className="mt-3 flex items-center justify-center gap-2 text-xs text-muted-foreground">
                <Loader2 className="size-4 animate-spin" /> Classifying against Barcelona rules…
              </p>
            )}
            {wasteError && (
              <p className="mt-3 rounded-xl bg-destructive/15 px-3 py-2 text-xs font-medium text-destructive">
                {wasteError}
              </p>
            )}
            {wasteResult && (
              <div className={`mt-3 rounded-xl border p-3 text-xs ${binColorClass(wasteResult.bin)}`}>
                <p className="font-semibold">
                  {wasteResult.item} → {wasteResult.bin}
                </p>
                <p className="mt-1 opacity-85">{wasteResult.instructions}</p>
              </div>
            )}
          </section>

          <section className="rounded-2xl border bg-card p-4">
            <h2 className="flex items-center gap-2 text-sm font-semibold">
              <Apple className="size-4 text-accent" /> Best-Before Fridge Tracker
            </h2>
            <p className="mt-0.5 text-[11px] text-muted-foreground">
              Tap the check mark when you use an item before expiry to log saved food.
            </p>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                addFood(foodName, foodDate);
                setFoodName("");
                setFoodDate("");
              }}
              className="mt-3 flex gap-1.5"
            >
              <input
                value={foodName}
                onChange={(e) => setFoodName(e.target.value)}
                placeholder="Item"
                className="min-w-0 flex-1 rounded-xl border bg-background px-3 py-2 text-xs"
              />
              <input
                type="date"
                value={foodDate}
                onChange={(e) => setFoodDate(e.target.value)}
                className="w-32 rounded-xl border bg-background px-2 py-2 text-xs"
              />
              <button
                aria-label="Add food item"
                className="grid size-9 shrink-0 place-items-center rounded-xl bg-primary text-primary-foreground"
              >
                <Plus className="size-4" />
              </button>
            </form>

            <div className="mt-3 space-y-2">
              {[...foods]
                .sort((a, b) => a.date.localeCompare(b.date))
                .map((f) => {
                  const d = daysLeft(f.date);
                  return (
                    <div
                      key={f.id}
                      className="flex items-center justify-between gap-2 rounded-xl bg-secondary/75 px-3 py-2 text-xs"
                    >
                      <span className="font-medium">{f.name}</span>
                      <span className="flex items-center gap-2">
                        <span
                          className={`font-mono text-[11px] font-semibold ${
                            d <= 1
                              ? "text-destructive"
                              : d <= 3
                                ? "text-amber-700"
                                : "text-muted-foreground"
                          }`}
                        >
                          {d < 0
                            ? "Expired"
                            : d === 0
                              ? "Today!"
                              : d === 1
                                ? "1d left"
                                : `${d}d left`}
                        </span>
                        <button
                          aria-label={`Mark ${f.name} used`}
                          title="Used before expiry (+0.4 kg saved)"
                          onClick={() => markFoodSaved(f.id)}
                          className="text-emerald-700 hover:text-emerald-900"
                        >
                          <CheckCircle2 className="size-4" />
                        </button>
                        <button
                          aria-label={`Remove ${f.name}`}
                          onClick={() => removeFood(f.id)}
                          className="text-muted-foreground hover:text-destructive"
                        >
                          <Trash2 className="size-3.5" />
                        </button>
                      </span>
                    </div>
                  );
                })}
            </div>
          </section>
        </div>
      )}

      {/* SUB-TAB 2: SHARED BOOKINGS */}
      {tab === "bookings" && (
        <section className="rounded-2xl border bg-card p-4">
          <h2 className="text-sm font-semibold">Shared Spaces</h2>
          <div className="mt-2.5 flex flex-wrap gap-1.5">
            {ROOMS.map((r) => (
              <button
                key={r}
                onClick={() => setRoom(r)}
                className={`rounded-full px-3 py-1 text-xs font-semibold ${
                  room === r ? "bg-primary text-primary-foreground" : "bg-secondary"
                }`}
              >
                {r}
              </button>
            ))}
          </div>

          <div className="mt-4 grid grid-cols-7 gap-1">
            {DAYS.map((d) => (
              <button
                key={d}
                onClick={() => setSelectedDay(d)}
                className={`rounded-xl py-2 text-xs font-semibold ${
                  selectedDay === d
                    ? "bg-slate-900 text-white"
                    : "bg-secondary/70 text-muted-foreground"
                }`}
              >
                {d}
              </button>
            ))}
          </div>

          <div className="mt-3 space-y-2">
            {SLOTS.map((s) => {
              const k = `${room}-${selectedDay}-${s}`;
              const isMine = k === mine;
              const isTaken = booked[k];
              return (
                <button
                  key={k}
                  onClick={() => book(k)}
                  className={`flex w-full items-center justify-between rounded-xl border px-3.5 py-2.5 text-xs font-semibold transition ${
                    isMine
                      ? "border-primary bg-primary text-primary-foreground"
                      : isTaken
                        ? "cursor-not-allowed bg-muted text-muted-foreground"
                        : "bg-background hover:border-primary"
                  }`}
                >
                  <span className="font-mono">{s}</span>
                  <span>{isMine ? "Booked by you (tap to cancel)" : isTaken ? "Taken" : "Available · Book"}</span>
                </button>
              );
            })}
          </div>
        </section>
      )}

      {/* SUB-TAB 3: BUILDING HUB (Announcements, Maintenance, Optional Flowers Add-on) */}
      {tab === "building" && (
        <div className="space-y-4">
          <section className="rounded-2xl border bg-card p-4">
            <h2 className="flex items-center gap-2 text-sm font-semibold">
              <Megaphone className="size-4 text-accent" /> Building Notices
            </h2>
            <div className="mt-2.5 space-y-2 text-xs">
              <div className="flex justify-between rounded-xl bg-secondary/70 px-3 py-2.5">
                <span className="font-medium">Water shut off</span>
                <span className="text-muted-foreground">Thu 9–12, Bldg A</span>
              </div>
              <div className="flex justify-between rounded-xl bg-secondary/70 px-3 py-2.5">
                <span className="font-medium">Roof-terrace meetup</span>
                <span className="text-muted-foreground">Dec 13 · 18:00</span>
              </div>
              <div className="flex justify-between rounded-xl bg-secondary/70 px-3 py-2.5">
                <span className="font-medium">New NFC bike room ready</span>
                <span className="text-muted-foreground">Active now</span>
              </div>
            </div>
          </section>

          <section className="rounded-2xl border bg-card p-4">
            <h2 className="flex items-center gap-2 text-sm font-semibold">
              <Wrench className="size-4 text-primary" /> Maintenance Report
            </h2>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (issue.trim()) {
                  setIssues([{ t: issue.trim(), s: "Ticket created" }, ...issues]);
                  setIssue("");
                }
              }}
              className="mt-2.5 flex gap-1.5"
            >
              <input
                value={issue}
                onChange={(e) => setIssue(e.target.value)}
                placeholder="Describe an issue…"
                className="min-w-0 flex-1 rounded-xl border bg-background px-3 py-2 text-xs"
              />
              <button className="rounded-xl bg-primary px-3.5 text-xs font-semibold text-primary-foreground">
                Send
              </button>
            </form>
            <div className="mt-2.5 space-y-1.5 text-xs">
              {issues.map((i, idx) => (
                <div key={idx} className="flex justify-between rounded-xl bg-secondary/70 px-3 py-2">
                  <span className="font-medium">{i.t}</span>
                  <span className="text-muted-foreground">{i.s}</span>
                </div>
              ))}
            </div>
          </section>

          {/* Optional lifestyle module tucked cleanly out of primary nav */}
          <Link
            to="/flowers"
            className="flex items-center justify-between rounded-2xl border bg-card p-3.5 transition hover:border-primary"
          >
            <div className="flex items-center gap-3">
              <span className="grid size-9 place-items-center rounded-xl bg-emerald-100 text-emerald-700">
                <Flower2 className="size-4" />
              </span>
              <div>
                <p className="text-xs font-semibold">Flick Flowers (Optional Add-on)</p>
                <p className="text-[11px] text-muted-foreground">
                  AI plant species &amp; watering reminders
                </p>
              </div>
            </div>
            <ChevronRight className="size-4 text-muted-foreground" />
          </Link>
        </div>
      )}
    </main>
  );
}
