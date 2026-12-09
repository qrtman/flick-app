import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { Box, Building2, Grid3x3, Lock, LockOpen, Nfc, RotateCw } from "lucide-react";
import { BoxyLocker3D, type BoxySceneMode } from "../components/BoxyLocker3D";
import { useFlick } from "../lib/flickData";

export const Route = createFileRoute("/model3d")({
  component: Hardware3DPage,
});

function Hardware3DPage() {
  const { bikeLocked, bikeScanning, triggerBikeNfc } = useFlick();
  const [sceneMode, setSceneMode] = useState<BoxySceneMode>("locker");
  const [wireframe, setWireframe] = useState(false);
  const [autoRotate, setAutoRotate] = useState(true);

  return (
    <main className="mx-auto max-w-7xl space-y-5 px-5 py-6">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b pb-4">
        <div>
          <p className="font-mono text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
            Interactive Boxy CAD Prototype · Three.js
          </p>
          <h1 className="font-display text-2xl font-semibold sm:text-3xl">
            Flick Hardware &amp; Building Architecture
          </h1>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="flex rounded-xl border bg-card p-1">
            <button
              onClick={() => setSceneMode("locker")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold ${
                sceneMode === "locker" ? "bg-primary text-primary-foreground" : "text-muted-foreground"
              }`}
            >
              <Box className="size-3.5" /> NFC Bike Locker
            </button>
            <button
              onClick={() => setSceneMode("building")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold ${
                sceneMode === "building"
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground"
              }`}
            >
              <Building2 className="size-3.5" /> Building Stack
            </button>
          </div>

          <button
            onClick={() => setWireframe((w) => !w)}
            className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-2 text-xs font-semibold ${
              wireframe ? "bg-slate-900 text-white" : "bg-card text-foreground"
            }`}
          >
            <Grid3x3 className="size-3.5" /> Wireframe
          </button>

          <button
            onClick={() => setAutoRotate((r) => !r)}
            className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-2 text-xs font-semibold ${
              autoRotate ? "bg-secondary text-secondary-foreground" : "bg-card text-muted-foreground"
            }`}
          >
            <RotateCw className="size-3.5" /> Orbit
          </button>

          {sceneMode === "locker" && (
            <button
              onClick={triggerBikeNfc}
              disabled={bikeScanning}
              className={`inline-flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-semibold text-white transition ${
                bikeLocked ? "bg-primary hover:opacity-95" : "bg-emerald-600 hover:bg-emerald-700"
              }`}
            >
              {bikeScanning ? (
                <Nfc className="size-4 animate-pulse" />
              ) : bikeLocked ? (
                <Lock className="size-4" />
              ) : (
                <LockOpen className="size-4" />
              )}
              {bikeScanning
                ? "Scanning NFC…"
                : bikeLocked
                  ? "Trigger NFC Unlock"
                  : "Lock Bike Locker"}
            </button>
          )}
        </div>
      </div>

      <div className="grid gap-5 lg:grid-cols-[1fr_320px]">
        <div className="space-y-2">
          <BoxyLocker3D
            mode={sceneMode}
            unlocked={!bikeLocked}
            scanning={bikeScanning}
            wireframe={wireframe}
            autoRotate={autoRotate}
          />
          <p className="font-mono text-[11px] text-muted-foreground">
            Drag anywhere on the canvas to inspect angles · State stays synced with Sofia’s Resident App &amp; Erik’s Access Log.
          </p>
        </div>

        <aside className="space-y-3">
          <div className="rounded-xl border bg-card p-4">
            <p className="font-mono text-[11px] font-semibold uppercase text-muted-foreground">
              Hardware Unit Economics (Table 7)
            </p>
            <dl className="mt-3 space-y-2 text-xs">
              <div className="flex justify-between">
                <dt className="text-muted-foreground">Building NFC Kit</dt>
                <dd className="font-mono font-semibold">€1,500 – €3,000</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted-foreground">Resident Starter Pack</dt>
                <dd className="font-mono font-semibold">€45 / unit</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted-foreground">Starter Pack COGS</dt>
                <dd className="font-mono font-semibold">€20 (~55% GM)</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted-foreground">Retrofit Install</dt>
                <dd className="font-mono font-semibold text-emerald-700">Zero Renovation</dd>
              </div>
            </dl>
          </div>

          <div className="rounded-xl border bg-card p-4 text-xs">
            <p className="font-mono text-[11px] font-semibold uppercase text-muted-foreground">
              {sceneMode === "locker" ? "Bike Locker Modules" : "Building Zones"}
            </p>
            {sceneMode === "locker" ? (
              <ul className="mt-2.5 space-y-2 text-muted-foreground">
                <li>
                  <strong className="text-foreground">1. NFC / BLE Pillar:</strong> 13.56MHz reader
                  with smartphone + physical key-card fallback.
                </li>
                <li>
                  <strong className="text-foreground">2. Sliding Security Door:</strong> Reinforced
                  frame + LED status strip (Amber = Locked, Mint = Open).
                </li>
                <li>
                  <strong className="text-foreground">3. E-Bike Charging Bay:</strong> Integrated
                  230V dock with per-bay power telemetry.
                </li>
                <li>
                  <strong className="text-foreground">4. Repairable Enclosure:</strong> Modular
                  aluminum &amp; oak panels built to minimize e-waste.
                </li>
              </ul>
            ) : (
              <ul className="mt-2.5 space-y-2 text-muted-foreground">
                <li>
                  <strong className="text-foreground">Ground Floor:</strong> Protected NFC bike
                  locker + color-coded Spanish recycling bay (Yellow/Blue/Green/Brown).
                </li>
                <li>
                  <strong className="text-foreground">Floors 1–3:</strong> Smart curtains, lighting,
                  and Apt 4B mobile control hub.
                </li>
                <li>
                  <strong className="text-foreground">Rooftop Terrace:</strong> Shared facility
                  booking + resident-voted planter upgrades (Flick Improve).
                </li>
              </ul>
            )}
          </div>
        </aside>
      </div>
    </main>
  );
}
