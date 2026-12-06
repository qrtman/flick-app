import { createFileRoute, Link } from "@tanstack/react-router";
import { useState } from "react";
import {
  DoorOpen,
  DoorClosed,
  Car,
  Lightbulb,
  Blinds,
  Bike,
  Lock,
  LockOpen,
  Nfc,
  Vote,
  Recycle,
  ChevronRight,
} from "lucide-react";

export const Route = createFileRoute("/")({
  component: Home,
});

function Home() {
  const [door, setDoor] = useState(false);
  const [gate, setGate] = useState(false);
  const [lights, setLights] = useState(true);
  const [curtains, setCurtains] = useState(false);
  const [locked, setLocked] = useState(true);
  const [scanning, setScanning] = useState(false);

  const toggleLock = () => {
    setScanning(true);
    setTimeout(() => {
      setLocked((l) => !l);
      setScanning(false);
    }, 1200);
  };

  return (
    <main className="mx-auto max-w-6xl px-5 py-10">
      <p className="text-sm font-medium text-muted-foreground">Good morning, Sofia</p>
      <h1 className="mt-1 font-display text-4xl font-semibold md:text-5xl">
        Residencial Diagonal · Apt 4B, Barcelona
      </h1>

      <section className="mt-8">
        <h2 className="text-sm font-semibold uppercase tracking-widest text-muted-foreground">
          Quick actions
        </h2>
        <div className="mt-4 grid grid-cols-2 gap-4 md:grid-cols-4">
          <Quick
            icon={door ? DoorOpen : DoorClosed}
            label="Front door"
            state={door ? "Open" : "Locked"}
            active={door}
            onClick={() => setDoor((d) => !d)}
          />
          <Quick
            icon={Car}
            label="Garage gate"
            state={gate ? "Opening…" : "Closed"}
            active={gate}
            onClick={() => {
              setGate(true);
              setTimeout(() => setGate(false), 2500);
            }}
          />
          <Quick
            icon={Lightbulb}
            label="Lights"
            state={lights ? "On" : "Off"}
            active={lights}
            onClick={() => setLights((l) => !l)}
          />
          <Quick
            icon={Blinds}
            label="Curtains"
            state={curtains ? "Raised" : "Lowered"}
            active={curtains}
            onClick={() => setCurtains((c) => !c)}
          />
        </div>
      </section>

      <section className="mt-6 grid gap-6 md:grid-cols-2">
        <div
          className={`flex items-center gap-5 rounded-3xl p-6 transition-colors ${
            locked ? "bg-primary text-primary-foreground" : "bg-brand text-brand-foreground"
          }`}
        >
          <button
            onClick={toggleLock}
            disabled={scanning}
            aria-label={locked ? "Unlock the bike room" : "Lock the bike room"}
            className={`grid size-20 shrink-0 place-items-center rounded-full border-4 border-current/30 ${scanning ? "animate-pulse" : ""}`}
          >
            {scanning ? (
              <Nfc className="size-8" />
            ) : locked ? (
              <Lock className="size-8" />
            ) : (
              <LockOpen className="size-8" />
            )}
          </button>
          <div>
            <p className="flex items-center gap-2 font-semibold">
              <Bike className="size-5" /> Bike room B
            </p>
            <p className="mt-1 text-sm opacity-80">
              {scanning
                ? "Hold your phone near the NFC reader…"
                : locked
                  ? "Locked – tap to unlock"
                  : "Unlocked – tap to lock"}
            </p>
          </div>
        </div>

        <div className="rounded-3xl border bg-card p-6">
          <p className="flex items-center gap-2 font-semibold">
            <Recycle className="size-5 text-brand" /> Waste collection
          </p>
          <div className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between rounded-xl bg-secondary px-4 py-2.5">
              <span className="font-medium">Organic (Brown bin)</span>
              <span className="text-muted-foreground">Tonight 21:00</span>
            </div>
            <div className="flex justify-between rounded-xl bg-secondary px-4 py-2.5">
              <span className="font-medium">Plastic &amp; packaging (Yellow bin)</span>
              <span className="text-muted-foreground">Tomorrow</span>
            </div>
          </div>
          <Link
            to="/living"
            className="mt-4 inline-flex items-center gap-1 text-sm font-semibold text-primary hover:underline"
          >
            More in Flick Living <ChevronRight className="size-4" />
          </Link>
        </div>
      </section>

      <section className="mt-6 grid gap-6 md:grid-cols-2">
        <Link
          to="/improve"
          className="group rounded-3xl border bg-card p-6 transition hover:-translate-y-1 hover:shadow-lg"
        >
          <p className="flex items-center gap-2 font-display text-2xl font-semibold">
            <Vote className="size-6 text-accent" /> Flick Improve
          </p>
          <p className="mt-2 text-muted-foreground">
            Suggest improvements, vote and follow how they get implemented in your building.
          </p>
          <p className="mt-4 text-sm font-semibold text-primary group-hover:underline">Open →</p>
        </Link>
        <Link
          to="/living"
          className="group rounded-3xl border bg-card p-6 transition hover:-translate-y-1 hover:shadow-lg"
        >
          <p className="flex items-center gap-2 font-display text-2xl font-semibold">
            <Recycle className="size-6 text-brand" /> Flick Living
          </p>
          <p className="mt-2 text-muted-foreground">
            Waste sorting AI, bookings, announcements, maintenance reports and food expiry dates.
          </p>
          <p className="mt-4 text-sm font-semibold text-primary group-hover:underline">Open →</p>
        </Link>
      </section>

      <footer className="py-8 text-center text-sm text-muted-foreground">© 2026 Flick</footer>
    </main>
  );
}

function Quick({
  icon: I,
  label,
  state,
  active,
  onClick,
}: {
  icon: typeof Lightbulb;
  label: string;
  state: string;
  active: boolean;
  onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      className={`flex flex-col items-start gap-3 rounded-3xl border p-5 text-left transition hover:-translate-y-0.5 hover:shadow-md ${
        active ? "bg-primary text-primary-foreground" : "bg-card"
      }`}
    >
      <span
        className={`grid size-11 place-items-center rounded-2xl ${active ? "bg-primary-foreground/15" : "bg-secondary"}`}
      >
        <I className="size-5" />
      </span>
      <span>
        <span className="block font-semibold">{label}</span>
        <span className={`text-sm ${active ? "opacity-75" : "text-muted-foreground"}`}>
          {state}
        </span>
      </span>
    </button>
  );
}
