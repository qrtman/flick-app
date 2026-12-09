import { createFileRoute } from "@tanstack/react-router";
import { Check, ShoppingBag, Sparkles } from "lucide-react";
import { D2C_ADDONS, PLANS, useFlick } from "../lib/flickData";

export const Route = createFileRoute("/plans")({
  component: Plans,
});

function Plans() {
  const { activePlan, setActivePlan, purchasedAddons, orderAddon } = useFlick();

  return (
    <main className="space-y-4">
      <div>
        <h1 className="font-display text-2xl font-semibold">Plans &amp; Add-ons</h1>
        <p className="text-xs text-muted-foreground">
          Core building access is free via Residencial Diagonal. Add optional eco or smart-home modules anytime.
        </p>
      </div>

      {/* Modular Subscriptions (Exact Table 7 Pricing) */}
      <section className="space-y-2.5">
        {PLANS.map((plan) => {
          const isCurrent = activePlan === plan.id;
          return (
            <div
              key={plan.id}
              className={`rounded-2xl border p-3.5 transition ${
                isCurrent ? "border-primary bg-primary/5" : "bg-card"
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <div>
                  <p className="flex items-center gap-1.5 text-sm font-semibold">
                    {plan.name}
                    {plan.id === "bundle" && (
                      <span className="inline-flex items-center gap-0.5 rounded-full bg-accent/25 px-2 py-0.5 text-[10px] font-semibold text-accent-foreground">
                        <Sparkles className="size-2.5" /> Best value
                      </span>
                    )}
                  </p>
                  <p className="text-[11px] text-muted-foreground">{plan.tagline}</p>
                </div>
                <div className="text-right">
                  <p className="font-mono text-base font-bold tabular-nums">
                    {plan.priceEur === 0 ? "Free" : `€${plan.priceEur.toFixed(2)}`}
                  </p>
                  {plan.priceEur > 0 && <p className="text-[10px] text-muted-foreground">/month</p>}
                </div>
              </div>

              <ul className="mt-2.5 space-y-1 text-[11px] text-muted-foreground">
                {plan.features.map((f) => (
                  <li key={f} className="flex items-center gap-1.5">
                    <Check className="size-3 shrink-0 text-emerald-600" />
                    <span>{f}</span>
                  </li>
                ))}
              </ul>

              <button
                onClick={() => setActivePlan(plan.id)}
                disabled={isCurrent}
                className={`mt-3 w-full rounded-xl py-2 text-xs font-semibold transition ${
                  isCurrent
                    ? "bg-secondary text-secondary-foreground"
                    : "bg-primary text-primary-foreground hover:opacity-95"
                }`}
              >
                {isCurrent ? "Active plan" : `Switch to ${plan.name}`}
              </button>
            </div>
          );
        })}
      </section>

      {/* Tier 3 In-App D2C Hardware Store (Exact Table 7 Pricing) */}
      <section className="rounded-2xl border bg-card p-4">
        <h2 className="flex items-center gap-1.5 text-sm font-semibold">
          <ShoppingBag className="size-4 text-primary" /> In-App Smart Hardware
        </h2>
        <p className="mt-0.5 text-[11px] text-muted-foreground">
          One-click delivery to Apt 4B · Syncs directly with your Flick account.
        </p>

        <div className="mt-3 space-y-2">
          {D2C_ADDONS.map((item) => {
            const ordered = purchasedAddons.includes(item.id);
            return (
              <div
                key={item.id}
                className="flex items-center justify-between gap-2 rounded-xl bg-secondary/65 p-3"
              >
                <div className="min-w-0">
                  <p className="text-xs font-semibold">{item.name}</p>
                  <p className="text-[11px] text-muted-foreground">{item.spec}</p>
                </div>
                <button
                  onClick={() => orderAddon(item.id, item.name, item.priceEur)}
                  disabled={ordered}
                  className={`shrink-0 rounded-xl px-3 py-1.5 font-mono text-xs font-semibold ${
                    ordered
                      ? "bg-emerald-100 text-emerald-800"
                      : "bg-slate-900 text-white hover:bg-slate-800"
                  }`}
                >
                  {ordered ? "Ordered ✓" : `€${item.priceEur}`}
                </button>
              </div>
            );
          })}
        </div>
      </section>
    </main>
  );
}
