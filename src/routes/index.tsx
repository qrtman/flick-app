import { createFileRoute, Link } from "@tanstack/react-router";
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
  Recycle,
  AlertTriangle,
  ChevronRight,
  Zap,
  Leaf,
  Box,
} from "lucide-react";
import { PLANS, useFlick } from "../lib/flickData";

export const Route = createFileRoute("/")({
  component: Home,
});

function Home() {
  const {
    doorOpen,
    toggleDoor,
    gateOpening,
    triggerGate,
    lightsOn,
    lightLevel,
    setLightsOn,
    setLightLevel,
    curtainPct,
    setCurtainPct,
    bikeLocked,
    bikeScanning,
    triggerBikeNfc,
    foods,
    savedFoodKg,
    scansCount,
    activePlan,
  } = useFlick();

  const plan = PLANS.find((p) => p.id === activePlan) ?? PLANS[0];
  const urgentFood = [...foods].sort((a, b) => a.date.localeCompare(b.date))[0];

  return (
    <main className="space-y-4">
      {/* Greeting & Resident Context */}
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="text-xs font-medium text-muted-foreground">Good morning, Sofia</p>
          <h1 className="font-display text-2xl font-semibold leading-tight">
            Residencial Diagonal
          </h1>
          <p className="text-xs text-muted-foreground">Apt 4B · Barcelona · NFC Active</p>
        </div>
        <Link
          to="/plans"
          className="shrink-0 rounded-full border bg-secondary px-2.5 py-1 text-[11px] font-semibold text-secondary-foreground"
        >
          {plan.name}
        </Link>
      </div>

      {/* Compact Eco Impact Bar */}
      <section className="grid grid-cols-3 gap-2 rounded-2xl border bg-card p-3">
        <div>
          <p className="flex items-center gap-1 text-[10px] font-semibold uppercase tracking-wide text-muted-foreground">
            <Leaf className="size-3 text-emerald-600" /> Food saved
          </p>
          <p className="mt-0.5 font-mono text-base font-semibold tabular-nums">{savedFoodKg} kg</p>
        </div>
        <div className="border-x px-2">
          <p className="text-[10px] font-semibold uppercase tracking-wide text-muted-foreground">
            AI scans
          </p>
          <p className="mt-0.5 font-mono text-base font-semibold tabular-nums">{scansCount}</p>
        </div>
        <div className="pl-1">
          <p className="text-[10px] font-semibold uppercase tracking-wide text-muted-foreground">
            CO₂ offset
          </p>
          <p className="mt-0.5 font-mono text-base font-semibold tabular-nums text-emerald-700">
            14.2 kg
          </p>
        </div>
      </section>

      {/* Hero Hardware Card: Bike Room B NFC Locker */}
      <section
        className={`rounded-3xl p-4 transition-colors ${
          bikeLocked
            ? "bg-primary text-primary-foreground"
            : "bg-emerald-600 text-white"
        }`}
      >
        <div className="flex items-center justify-between">
          <span className="flex items-center gap-1.5 text-sm font-semibold">
            <Bike className="size-4" /> Bike Room B · Bay #04
          </span>
          <span className="inline-flex items-center gap-1 rounded-full bg-white/15 px-2 py-0.5 font-mono text-[11px]">
            <Zap className="size-3" /> E-bike 84%
          </span>
        </div>

        <div className="mt-3 flex items-center gap-4">
          <button
            onClick={triggerBikeNfc}
            disabled={bikeScanning}
            aria-label={bikeLocked ? "Unlock the bike room" : "Lock the bike room"}
            className={`grid size-16 shrink-0 place-items-center rounded-2xl border-2 border-white/30 bg-white/10 transition hover:bg-white/20 ${
              bikeScanning ? "animate-pulse" : ""
            }`}
          >
            {bikeScanning ? (
              <Nfc className="size-7" />
            ) : bikeLocked ? (
              <Lock className="size-7" />
            ) : (
              <LockOpen className="size-7" />
            )}
          </button>
          <div className="min-w-0 flex-1">
            <p className="text-sm font-semibold">
              {bikeScanning
                ? "Authenticating NFC…"
                : bikeLocked
                  ? "Locked · Tap to unlock"
                  : "Unlocked · Bay #04 open"}
            </p>
            <p className="mt-0.5 text-xs opacity-80">
              NFC phone + backup key card · Auto-relocks in 30s
            </p>
            <Link
              to="/model3d"
              className="mt-2 inline-flex items-center gap-1 text-[11px] font-semibold underline decoration-white/50 underline-offset-2"
            >
              <Box className="size-3" /> Inspect 3D locker model
            </Link>
          </div>
        </div>
      </section>

      {/* Quick Smart Controls */}
      <section>
        <h2 className="mb-2 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
          Building &amp; Apt 4B Access
        </h2>
        <div className="grid grid-cols-2 gap-2.5">
          <button
            onClick={toggleDoor}
            className={`flex flex-col items-start gap-2 rounded-2xl border p-3.5 text-left transition ${
              doorOpen ? "bg-primary text-primary-foreground" : "bg-card hover:border-primary/40"
            }`}
          >
            <span
              className={`grid size-9 place-items-center rounded-xl ${
                doorOpen ? "bg-white/15" : "bg-secondary text-primary"
              }`}
            >
              {doorOpen ? <DoorOpen className="size-4" /> : <DoorClosed className="size-4" />}
            </span>
            <div>
              <p className="text-sm font-semibold">Front door</p>
              <p className={`text-xs ${doorOpen ? "opacity-80" : "text-muted-foreground"}`}>
                {doorOpen ? "Unlocked (NFC)" : "Locked"}
              </p>
            </div>
          </button>

          <button
            onClick={triggerGate}
            className={`flex flex-col items-start gap-2 rounded-2xl border p-3.5 text-left transition ${
              gateOpening ? "bg-primary text-primary-foreground" : "bg-card hover:border-primary/40"
            }`}
          >
            <span
              className={`grid size-9 place-items-center rounded-xl ${
                gateOpening ? "bg-white/15" : "bg-secondary text-primary"
              }`}
            >
              <Car className="size-4" />
            </span>
            <div>
              <p className="text-sm font-semibold">Garage gate</p>
              <p className={`text-xs ${gateOpening ? "opacity-80" : "text-muted-foreground"}`}>
                {gateOpening ? "Opening…" : "Closed"}
              </p>
            </div>
          </button>

          {/* Interactive Smart Lights Card */}
          <div className="rounded-2xl border bg-card p-3.5">
            <div className="flex items-center justify-between">
              <button
                onClick={() => setLightsOn(!lightsOn)}
                className={`grid size-9 place-items-center rounded-xl transition ${
                  lightsOn ? "bg-amber-400/25 text-amber-700" : "bg-secondary text-muted-foreground"
                }`}
                aria-label="Toggle lights"
              >
                <Lightbulb className="size-4" />
              </button>
              <span className="font-mono text-xs font-semibold tabular-nums text-muted-foreground">
                {lightsOn ? `${lightLevel}%` : "Off"}
              </span>
            </div>
            <p className="mt-2 text-sm font-semibold">Lights</p>
            <input
              type="range"
              min={10}
              max={100}
              value={lightsOn ? lightLevel : 0}
              onChange={(e) => {
                const v = Number(e.target.value);
                setLightLevel(v);
                setLightsOn(v > 0);
              }}
              aria-label="Light brightness"
              className="mt-1.5 h-1.5 w-full cursor-pointer accent-primary"
            />
          </div>

          {/* Interactive Smart Curtains Card */}
          <div className="rounded-2xl border bg-card p-3.5">
            <div className="flex items-center justify-between">
              <button
                onClick={() => setCurtainPct(curtainPct > 50 ? 0 : 100)}
                className={`grid size-9 place-items-center rounded-xl transition ${
                  curtainPct > 0 ? "bg-primary/15 text-primary" : "bg-secondary text-muted-foreground"
                }`}
                aria-label="Toggle curtains"
              >
                <Blinds className="size-4" />
              </button>
              <span className="font-mono text-xs font-semibold tabular-nums text-muted-foreground">
                {curtainPct}%
              </span>
            </div>
            <p className="mt-2 text-sm font-semibold">Curtains</p>
            <input
              type="range"
              min={0}
              max={100}
              value={curtainPct}
              onChange={(e) => setCurtainPct(Number(e.target.value))}
              aria-label="Curtain position"
              className="mt-1.5 h-1.5 w-full cursor-pointer accent-primary"
            />
          </div>
        </div>
      </section>

      {/* Today's Actionable Eco Reminders */}
      <section className="rounded-2xl border bg-card p-4">
        <div className="flex items-center justify-between">
          <h2 className="flex items-center gap-1.5 text-sm font-semibold">
            <Recycle className="size-4 text-emerald-600" /> Today’s Reminders
          </h2>
          <Link
            to="/living"
            className="inline-flex items-center gap-0.5 text-xs font-semibold text-primary hover:underline"
          >
            Open Living <ChevronRight className="size-3.5" />
          </Link>
        </div>

        <div className="mt-3 space-y-2 text-xs">
          <div className="flex items-center justify-between rounded-xl bg-amber-50 px-3 py-2.5">
            <span className="flex items-center gap-2 font-medium text-amber-950">
              <span className="size-2.5 rounded-full bg-amber-800" />
              Organic (Brown bin)
            </span>
            <span className="font-mono text-[11px] font-semibold text-amber-900">Tonight 21:00</span>
          </div>

          <div className="flex items-center justify-between rounded-xl bg-yellow-50 px-3 py-2.5">
            <span className="flex items-center gap-2 font-medium text-yellow-950">
              <span className="size-2.5 rounded-full bg-yellow-400" />
              Plastic &amp; cans (Yellow bin)
            </span>
            <span className="font-mono text-[11px] font-semibold text-yellow-900">Tomorrow</span>
          </div>

          {urgentFood && (
            <Link
              to="/living"
              className="flex items-center justify-between rounded-xl bg-rose-50 px-3 py-2.5 text-rose-900"
            >
              <span className="flex items-center gap-2 font-medium">
                <AlertTriangle className="size-3.5 text-rose-600" />
                Fridge: {urgentFood.name}
              </span>
              <span className="font-mono text-[11px] font-semibold">Use soon →</span>
            </Link>
          )}
        </div>
      </section>
    </main>
  );
}
