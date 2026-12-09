import { createFileRoute } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import {
  Receipt,
  Cpu,
  ClipboardCheck,
  BarChart3,
  Download,
  Plus,
  Check,
  ShieldCheck,
  ArrowRight,
  Lock,
  LockOpen,
} from "lucide-react";
import {
  IMPROVE_STEPS,
  PILOT_BUDGET_ITEMS,
  useFlick,
  type LedgerEntry,
} from "../lib/flickData";

export const Route = createFileRoute("/manager")({
  component: ManagerConsole,
});

type ConsoleTab = "financials" | "hardware" | "governance" | "economics";

const CATEGORIES: Array<"All" | LedgerEntry["category"]> = [
  "All",
  "B2B SaaS",
  "B2C Subs",
  "Hardware",
  "Maintenance",
  "Savings",
];

function eur(n: number): string {
  const sign = n < 0 ? "-" : "";
  return `${sign}€${Math.abs(n).toLocaleString("en-IE", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

function ManagerConsole() {
  const {
    ledger,
    addLedgerEntry,
    markLedgerPaid,
    accessLogs,
    proposals,
    advanceProposalStep,
    bikeLocked,
    triggerBikeNfc,
  } = useFlick();

  const [tab, setTab] = useState<ConsoleTab>("financials");
  const [catFilter, setCatFilter] = useState<"All" | LedgerEntry["category"]>("All");
  const [showNewRow, setShowNewRow] = useState(false);

  // Add ledger entry form state
  const [entryCat, setEntryCat] = useState<LedgerEntry["category"]>("Maintenance");
  const [entryEntity, setEntryEntity] = useState("");
  const [entryDesc, setEntryDesc] = useState("");
  const [entryAmount, setEntryAmount] = useState("");
  const [entryStatus, setEntryStatus] = useState<LedgerEntry["status"]>("Pending");

  // Unit economics interactive projection (Table 7 & Table 8)
  const [pilotBuildings, setPilotBuildings] = useState(10);

  const filteredLedger = useMemo(
    () => (catFilter === "All" ? ledger : ledger.filter((r) => r.category === catFilter)),
    [ledger, catFilter],
  );

  const totals = useMemo(() => {
    const inflows = ledger
      .filter((r) => r.amountEur > 0)
      .reduce((acc, r) => acc + r.amountEur, 0);
    const outflows = ledger
      .filter((r) => r.amountEur < 0)
      .reduce((acc, r) => acc + Math.abs(r.amountEur), 0);
    const pendingCount = ledger.filter((r) => r.status !== "Paid").length;
    const b2bSaas = ledger
      .filter((r) => r.category === "B2B SaaS")
      .reduce((acc, r) => acc + r.amountEur, 0);
    const b2cSubs = ledger
      .filter((r) => r.category === "B2C Subs")
      .reduce((acc, r) => acc + r.amountEur, 0);
    return {
      inflows,
      outflows,
      net: inflows - outflows,
      pendingCount,
      b2bSaas,
      b2cSubs,
    };
  }, [ledger]);

  const exportCsv = () => {
    const header = ["Invoice ID", "Date", "Category", "Entity", "Description", "Amount (EUR)", "Status"];
    const rows = filteredLedger.map((r) => [
      r.id,
      r.date,
      r.category,
      `"${r.entity.replaceAll('"', '""')}"`,
      `"${r.description.replaceAll('"', '""')}"`,
      r.amountEur.toFixed(2),
      r.status,
    ]);
    const csv = [header.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "flick-financial-report-dec-2026.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleAddEntry = (e: React.FormEvent) => {
    e.preventDefault();
    const numeric = Number(entryAmount);
    if (!entryEntity.trim() || !entryDesc.trim() || Number.isNaN(numeric) || numeric === 0) return;
    const signed = entryCat === "Maintenance" ? -Math.abs(numeric) : numeric;
    addLedgerEntry({
      date: new Date().toISOString().slice(0, 10),
      category: entryCat,
      entity: entryEntity.trim(),
      description: entryDesc.trim(),
      amountEur: signed,
      status: entryStatus,
    });
    setEntryEntity("");
    setEntryDesc("");
    setEntryAmount("");
    setShowNewRow(false);
  };

  // Pilot projections based on Table 7 (avg 80 units/building, €2,200 kit, 50% starter packs, 30% B2C attach @ €3.80 blended)
  const unitsPerBuilding = 80;
  const totalUnits = pilotBuildings * unitsPerBuilding;
  const upfrontHardwareRev = pilotBuildings * 2200 + Math.round(totalUnits * 0.5) * 45;
  const upfrontHardwareGrossProfit =
    pilotBuildings * 1100 + Math.round(totalUnits * 0.5) * (45 - 20);
  const annualB2bSaas = totalUnits * 1.0 * 12;
  const annualB2cSubs = Math.round(totalUnits * 0.3) * 3.8 * 12;
  const annualRecurringRev = annualB2bSaas + annualB2cSubs;
  const totalYear1Rev = upfrontHardwareRev + annualRecurringRev;

  return (
    <div className="min-h-[calc(100vh-57px)] bg-slate-50 text-slate-900">
      <div className="mx-auto grid max-w-7xl grid-cols-1 lg:grid-cols-[240px_1fr]">
        {/* Technical Left Sidebar */}
        <aside className="border-b border-slate-200 bg-white p-4 lg:min-h-[calc(100vh-57px)] lg:border-r lg:border-b-0">
          <div className="border-b border-slate-200 pb-3">
            <p className="font-mono text-[10px] font-semibold uppercase tracking-wider text-slate-500">
              Property Manager Console
            </p>
            <p className="mt-1 text-sm font-bold text-slate-900">Residencial Diagonal</p>
            <p className="font-mono text-[11px] text-slate-500">
              Erik · Admin · 120 Units · BCN
            </p>
          </div>

          <nav className="mt-3 flex gap-1 overflow-x-auto lg:flex-col">
            {(
              [
                ["financials", "Financials & Ledger", Receipt],
                ["hardware", "Hardware & Access", Cpu],
                ["governance", "Improve Approvals", ClipboardCheck],
                ["economics", "Pilot Budget & ROI", BarChart3],
              ] as const
            ).map(([id, label, Icon]) => (
              <button
                key={id}
                onClick={() => setTab(id)}
                className={`flex shrink-0 items-center gap-2 rounded-lg px-3 py-2 text-left text-xs font-semibold transition-colors ${
                  tab === id
                    ? "bg-slate-900 text-white"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <Icon className="size-4" />
                <span>{label}</span>
              </button>
            ))}
          </nav>

          <div className="mt-6 hidden rounded-lg border border-slate-200 bg-slate-50 p-3 lg:block">
            <p className="flex items-center gap-1.5 text-[11px] font-semibold text-slate-700">
              <ShieldCheck className="size-3.5 text-emerald-700" /> GDPR Privacy Mode
            </p>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-500">
              Access logs use anonymized unit IDs (<code className="font-mono font-semibold text-slate-700">RES-4B</code>). Private food/home data is strictly
              isolated from property management.
            </p>
          </div>
        </aside>

        {/* Main Technical Content */}
        <main className="p-5 lg:p-6">
          {/* TAB 1: FINANCIALS & ACCOUNTING LEDGER */}
          {tab === "financials" && (
            <div className="space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-4">
                <div>
                  <h1 className="text-xl font-bold tracking-tight">
                    Financial Reporting &amp; Accounting Ledger
                  </h1>
                  <p className="font-mono text-xs text-slate-500">
                    Period: Dec 2026 · Currency: EUR · Residencial Diagonal (120 apartments)
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setShowNewRow((v) => !v)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-800 hover:bg-slate-100"
                  >
                    <Plus className="size-3.5" /> Record Entry
                  </button>
                  <button
                    onClick={exportCsv}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-800"
                  >
                    <Download className="size-3.5" /> Export CSV
                  </button>
                </div>
              </div>

              {/* 4 Sharp Financial KPI Cards */}
              <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
                <KpiCard
                  label="B2B SaaS Billing"
                  value={eur(totals.b2bSaas)}
                  sub="120 apts × €1.00 / mo"
                />
                <KpiCard
                  label="B2C Resident MRR"
                  value={eur(totals.b2cSubs)}
                  sub="41 / 120 active (34.2% attach)"
                />
                <KpiCard
                  label="Gross Inflows + Savings"
                  value={eur(totals.inflows)}
                  sub={`Outflows: ${eur(-totals.outflows)}`}
                />
                <KpiCard
                  label="Net Monthly Position"
                  value={eur(totals.net)}
                  sub={`${totals.pendingCount} open invoice(s)`}
                  highlight={totals.net >= 0}
                />
              </div>

              {/* Monthly P&L Compact Summary Table */}
              <div className="grid gap-4 xl:grid-cols-3">
                <section className="rounded-xl border border-slate-200 bg-white p-4 xl:col-span-2">
                  <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    Monthly P&amp;L Breakdown (Building Level)
                  </h2>
                  <div className="mt-3 overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead>
                        <tr className="border-b border-slate-200 text-slate-500">
                          <th className="pb-2 font-semibold">Line Item</th>
                          <th className="pb-2 font-semibold">Basis (Table 7)</th>
                          <th className="pb-2 text-right font-semibold">Amount (EUR)</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 font-mono tabular-nums">
                        <tr>
                          <td className="py-2 font-sans font-medium">B2B Admin SaaS</td>
                          <td className="py-2 font-sans text-slate-500">120 units × €1.00/mo</td>
                          <td className="py-2 text-right text-emerald-700">+€120.00</td>
                        </tr>
                        <tr>
                          <td className="py-2 font-sans font-medium">B2C Modular Subscriptions</td>
                          <td className="py-2 font-sans text-slate-500">
                            €2.99 / €3.99 / €5.99 tiers (~85% GM)
                          </td>
                          <td className="py-2 text-right text-emerald-700">
                            +{eur(totals.b2cSubs)}
                          </td>
                        </tr>
                        <tr>
                          <td className="py-2 font-sans font-medium">
                            Starter Pack Margin (12 units)
                          </td>
                          <td className="py-2 font-sans text-slate-500">
                            €45 price − €20 COGS (55.6% GM)
                          </td>
                          <td className="py-2 text-right text-emerald-700">+€300.00</td>
                        </tr>
                        <tr>
                          <td className="py-2 font-sans font-medium">
                            Verified Owner OpEx Savings
                          </td>
                          <td className="py-2 font-sans text-slate-500">
                            Zero physical key re-cuts + LED/curtain savings
                          </td>
                          <td className="py-2 text-right text-emerald-700">+€320.00</td>
                        </tr>
                        <tr>
                          <td className="py-2 font-sans font-medium">
                            Hardware Amortization &amp; Maintenance
                          </td>
                          <td className="py-2 font-sans text-slate-500">
                            €2,400 kit/24m + local vendor tickets
                          </td>
                          <td className="py-2 text-right text-rose-700">
                            {eur(-totals.outflows)}
                          </td>
                        </tr>
                      </tbody>
                    </table>
                  </div>
                </section>

                <section className="rounded-xl border border-slate-200 bg-white p-4">
                  <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    Building Hardware Payback
                  </h2>
                  <dl className="mt-3 space-y-2.5 text-xs">
                    <div className="flex justify-between">
                      <dt className="text-slate-500">Building NFC Kit CapEx</dt>
                      <dd className="font-mono font-semibold tabular-nums">€2,400.00</dd>
                    </div>
                    <div className="flex justify-between">
                      <dt className="text-slate-500">Monthly Owner Savings</dt>
                      <dd className="font-mono font-semibold text-emerald-700 tabular-nums">
                        €320.00 / mo
                      </dd>
                    </div>
                    <div className="flex justify-between">
                      <dt className="text-slate-500">Monthly B2B SaaS Fee</dt>
                      <dd className="font-mono font-semibold tabular-nums">€120.00 / mo</dd>
                    </div>
                    <div className="flex justify-between border-t border-slate-200 pt-2">
                      <dt className="font-semibold text-slate-900">Net Owner Benefit</dt>
                      <dd className="font-mono font-bold text-emerald-700 tabular-nums">
                        +€200.00 / mo
                      </dd>
                    </div>
                    <div className="flex justify-between">
                      <dt className="font-semibold text-slate-900">Est. Payback Period</dt>
                      <dd className="font-mono font-bold tabular-nums">12.0 months</dd>
                    </div>
                  </dl>
                </section>
              </div>

              {/* Add Entry Drawer */}
              {showNewRow && (
                <form
                  onSubmit={handleAddEntry}
                  className="grid gap-2.5 rounded-xl border border-slate-300 bg-white p-4 sm:grid-cols-6"
                >
                  <select
                    value={entryCat}
                    onChange={(e) => setEntryCat(e.target.value as LedgerEntry["category"])}
                    className="rounded-lg border border-slate-300 px-2.5 py-2 text-xs"
                  >
                    {CATEGORIES.filter((c) => c !== "All").map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                  <input
                    value={entryEntity}
                    onChange={(e) => setEntryEntity(e.target.value)}
                    placeholder="Counterparty / Unit"
                    className="rounded-lg border border-slate-300 px-2.5 py-2 text-xs"
                  />
                  <input
                    value={entryDesc}
                    onChange={(e) => setEntryDesc(e.target.value)}
                    placeholder="Description"
                    className="rounded-lg border border-slate-300 px-2.5 py-2 text-xs sm:col-span-2"
                  />
                  <input
                    type="number"
                    step="0.01"
                    value={entryAmount}
                    onChange={(e) => setEntryAmount(e.target.value)}
                    placeholder="Amount €"
                    className="rounded-lg border border-slate-300 px-2.5 py-2 font-mono text-xs"
                  />
                  <div className="flex gap-1.5">
                    <select
                      value={entryStatus}
                      onChange={(e) => setEntryStatus(e.target.value as LedgerEntry["status"])}
                      className="min-w-0 flex-1 rounded-lg border border-slate-300 px-2 py-2 text-xs"
                    >
                      <option value="Paid">Paid</option>
                      <option value="Pending">Pending</option>
                      <option value="Overdue">Overdue</option>
                    </select>
                    <button className="rounded-lg bg-slate-900 px-3 py-2 text-xs font-semibold text-white">
                      Save
                    </button>
                  </div>
                </form>
              )}

              {/* Accounting Ledger Table */}
              <section className="rounded-xl border border-slate-200 bg-white">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 px-4 py-3">
                  <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    Transaction &amp; Invoice Ledger
                  </h2>
                  <div className="flex flex-wrap gap-1">
                    {CATEGORIES.map((c) => (
                      <button
                        key={c}
                        onClick={() => setCatFilter(c)}
                        className={`rounded-md px-2.5 py-1 text-[11px] font-semibold ${
                          catFilter === c
                            ? "bg-slate-900 text-white"
                            : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                        }`}
                      >
                        {c}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 bg-slate-50 text-[11px] text-slate-500">
                        <th className="px-4 py-2.5 font-semibold">Invoice ID</th>
                        <th className="px-4 py-2.5 font-semibold">Date</th>
                        <th className="px-4 py-2.5 font-semibold">Category</th>
                        <th className="px-4 py-2.5 font-semibold">Entity &amp; Detail</th>
                        <th className="px-4 py-2.5 text-right font-semibold">Amount</th>
                        <th className="px-4 py-2.5 font-semibold">Status</th>
                        <th className="px-4 py-2.5 text-right font-semibold">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {filteredLedger.map((row) => (
                        <tr key={row.id} className="hover:bg-slate-50">
                          <td className="px-4 py-2.5 font-mono text-[11px] font-semibold text-slate-700">
                            {row.id}
                          </td>
                          <td className="px-4 py-2.5 font-mono text-[11px] text-slate-500">
                            {row.date}
                          </td>
                          <td className="px-4 py-2.5">
                            <span className="rounded border border-slate-200 bg-slate-50 px-2 py-0.5 text-[11px] font-medium">
                              {row.category}
                            </span>
                          </td>
                          <td className="px-4 py-2.5">
                            <p className="font-semibold text-slate-900">{row.entity}</p>
                            <p className="text-[11px] text-slate-500">{row.description}</p>
                          </td>
                          <td
                            className={`px-4 py-2.5 text-right font-mono font-semibold tabular-nums ${
                              row.amountEur >= 0 ? "text-emerald-700" : "text-rose-700"
                            }`}
                          >
                            {row.amountEur >= 0 ? `+${eur(row.amountEur)}` : eur(row.amountEur)}
                          </td>
                          <td className="px-4 py-2.5">
                            <span
                              className={`inline-block rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                                row.status === "Paid"
                                  ? "bg-emerald-100 text-emerald-800"
                                  : row.status === "Overdue"
                                    ? "bg-rose-100 text-rose-800"
                                    : "bg-amber-100 text-amber-800"
                              }`}
                            >
                              {row.status}
                            </span>
                          </td>
                          <td className="px-4 py-2.5 text-right">
                            {row.status !== "Paid" ? (
                              <button
                                onClick={() => markLedgerPaid(row.id)}
                                className="inline-flex items-center gap-1 rounded border border-slate-300 px-2 py-1 text-[11px] font-semibold text-slate-700 hover:bg-slate-900 hover:text-white"
                              >
                                <Check className="size-3" /> Mark paid
                              </button>
                            ) : (
                              <span className="font-mono text-[11px] text-slate-400">Reconciled</span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            </div>
          )}

          {/* TAB 2: HARDWARE TELEMETRY & ACCESS LOGS */}
          {tab === "hardware" && (
            <div className="space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-4">
                <div>
                  <h1 className="text-xl font-bold tracking-tight">
                    NFC Hardware Telemetry &amp; Access Audit
                  </h1>
                  <p className="font-mono text-xs text-slate-500">
                    Retrofit NFC / BLE 5.3 Controllers · 3 Nodes Online · 99.94% Uptime
                  </p>
                </div>
                <button
                  onClick={triggerBikeNfc}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-800"
                >
                  {bikeLocked ? <LockOpen className="size-3.5" /> : <Lock className="size-3.5" />}
                  Remote Override: Bike Room B ({bikeLocked ? "Locked" : "Unlocked"})
                </button>
              </div>

              <div className="grid gap-3 md:grid-cols-3">
                {[
                  {
                    id: "MAIN-DOOR-01",
                    loc: "Lobby Entrance · Street Side",
                    status: "Online",
                    metric: "184 unlocks / 24h",
                    fw: "v2.4.1 · Retrofit 12V",
                  },
                  {
                    id: "GARAGE-GATE-01",
                    loc: "Level -1 Vehicle Ramp",
                    status: "Online",
                    metric: "62 gate cycles / 24h",
                    fw: "v2.4.1 · Relay Bridge",
                  },
                  {
                    id: "BIKE-LOCKER-B",
                    loc: "Courtyard B · 16 Bays",
                    status: bikeLocked ? "Secured (Locked)" : "Open (Bay #04)",
                    metric: "14 / 16 bays occupied · 4.2 kWh",
                    fw: "v2.5.0 · NFC + E-Bike Dock",
                  },
                ].map((n) => (
                  <div key={n.id} className="rounded-xl border border-slate-200 bg-white p-4">
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-xs font-bold text-slate-900">{n.id}</span>
                      <span className="rounded-full bg-emerald-100 px-2 py-0.5 font-mono text-[10px] font-semibold text-emerald-800">
                        {n.status}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-slate-600">{n.loc}</p>
                    <p className="mt-3 font-mono text-xs font-semibold text-slate-900">{n.metric}</p>
                    <p className="mt-0.5 font-mono text-[11px] text-slate-400">{n.fw}</p>
                  </div>
                ))}
              </div>

              <section className="rounded-xl border border-slate-200 bg-white">
                <div className="border-b border-slate-200 px-4 py-3">
                  <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    Live GDPR-Minimized Access Log (Synced with Resident App)
                  </h2>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 bg-slate-50 text-[11px] text-slate-500">
                        <th className="px-4 py-2 font-semibold">Event ID</th>
                        <th className="px-4 py-2 font-semibold">Timestamp</th>
                        <th className="px-4 py-2 font-semibold">Resident Token</th>
                        <th className="px-4 py-2 font-semibold">Hardware Node</th>
                        <th className="px-4 py-2 font-semibold">Method</th>
                        <th className="px-4 py-2 font-semibold">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 font-mono text-[11px]">
                      {accessLogs.map((log) => (
                        <tr key={log.id}>
                          <td className="px-4 py-2.5 text-slate-500">{log.id}</td>
                          <td className="px-4 py-2.5">{log.timestamp}</td>
                          <td className="px-4 py-2.5 font-semibold text-slate-900">
                            {log.residentCode}
                          </td>
                          <td className="px-4 py-2.5 font-sans font-medium">{log.node}</td>
                          <td className="px-4 py-2.5 font-sans text-slate-600">{log.method}</td>
                          <td className="px-4 py-2.5">
                            <span className="rounded bg-slate-100 px-2 py-0.5 font-sans font-semibold text-slate-800">
                              {log.action}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            </div>
          )}

          {/* TAB 3: IMPROVE GOVERNANCE QUEUE */}
          {tab === "governance" && (
            <div className="space-y-5">
              <div className="border-b border-slate-200 pb-4">
                <h1 className="text-xl font-bold tracking-tight">
                  Flick Improve — Capital Approval Queue
                </h1>
                <p className="font-mono text-xs text-slate-500">
                  Advancing a milestone updates all 120 resident mobile apps in real time.
                </p>
              </div>

              <div className="rounded-xl border border-slate-200 bg-white overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 bg-slate-50 text-[11px] text-slate-500">
                      <th className="px-4 py-2.5 font-semibold">Proposal</th>
                      <th className="px-4 py-2.5 font-semibold">Votes</th>
                      <th className="px-4 py-2.5 font-semibold">Est. CapEx</th>
                      <th className="px-4 py-2.5 font-semibold">Current Stage</th>
                      <th className="px-4 py-2.5 text-right font-semibold">Management Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {[...proposals]
                      .sort((a, b) => b.votes - a.votes)
                      .map((p) => {
                        const isDone = p.step >= IMPROVE_STEPS.length - 1;
                        return (
                          <tr key={p.id}>
                            <td className="px-4 py-3">
                              <p className="font-semibold text-slate-900">{p.title}</p>
                              <p className="text-[11px] text-slate-500">{p.desc}</p>
                            </td>
                            <td className="px-4 py-3 font-mono font-bold tabular-nums">
                              {p.votes}
                            </td>
                            <td className="px-4 py-3 font-mono tabular-nums">
                              €{p.capexEur.toLocaleString()}
                            </td>
                            <td className="px-4 py-3">
                              <span className="rounded-full bg-slate-100 px-2.5 py-1 text-[11px] font-semibold text-slate-800">
                                {p.step + 1}/6 · {IMPROVE_STEPS[p.step]}
                              </span>
                            </td>
                            <td className="px-4 py-3 text-right">
                              <button
                                onClick={() => advanceProposalStep(p.id)}
                                disabled={isDone}
                                className="inline-flex items-center gap-1 rounded-lg bg-slate-900 px-3 py-1.5 text-[11px] font-semibold text-white hover:bg-slate-800 disabled:bg-slate-200 disabled:text-slate-500"
                              >
                                {isDone ? "Completed" : "Advance Stage"}
                                {!isDone && <ArrowRight className="size-3" />}
                              </button>
                            </td>
                          </tr>
                        );
                      })}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* TAB 4: YEAR 1 PILOT BUDGET & UNIT ECONOMICS (Table 7 & Table 8) */}
          {tab === "economics" && (
            <div className="space-y-5">
              <div className="border-b border-slate-200 pb-4">
                <h1 className="text-xl font-bold tracking-tight">
                  Year-1 Pilot Budget (€85,000) &amp; Unit Economics Simulator
                </h1>
                <p className="font-mono text-xs text-slate-500">
                  100% aligned with Business Plan Table 7 (Pricing) &amp; Table 8 (Start-up Costs)
                </p>
              </div>

              <section className="rounded-xl border border-slate-200 bg-white p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                      Spain Rollout Scenario Simulator
                    </h2>
                    <p className="mt-0.5 text-xs text-slate-600">
                      Assumes 80 units/building · €2,200 avg kit · 50% starter packs (€45 / €20 COGS) · 30% B2C conversion
                    </p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="font-mono text-sm font-bold tabular-nums">
                      {pilotBuildings} buildings ({totalUnits.toLocaleString()} apts)
                    </span>
                    <input
                      type="range"
                      min={1}
                      max={50}
                      value={pilotBuildings}
                      onChange={(e) => setPilotBuildings(Number(e.target.value))}
                      className="w-40 accent-slate-900"
                    />
                  </div>
                </div>

                <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
                  <KpiCard
                    label="Upfront Hardware Revenue"
                    value={eur(upfrontHardwareRev)}
                    sub={`Est. Gross Profit: ${eur(upfrontHardwareGrossProfit)}`}
                  />
                  <KpiCard
                    label="Annual B2B SaaS"
                    value={eur(annualB2bSaas)}
                    sub="€1.00 / apt / month"
                  />
                  <KpiCard
                    label="Annual B2C Subscriptions"
                    value={eur(annualB2cSubs)}
                    sub="~85% gross margin"
                  />
                  <KpiCard
                    label="Combined Year-1 Revenue"
                    value={eur(totalYear1Rev)}
                    sub={`vs. €85,000 Pilot Budget`}
                    highlight={totalYear1Rev >= 85000}
                  />
                </div>
              </section>

              <section className="rounded-xl border border-slate-200 bg-white p-4">
                <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                  Table 8 · Estimated Year-1 Pilot Capital Allocation (€85,000 Total)
                </h2>
                <div className="mt-3 space-y-2.5">
                  {PILOT_BUDGET_ITEMS.map((item) => (
                    <div key={item.category} className="space-y-1">
                      <div className="flex justify-between text-xs">
                        <span className="font-medium text-slate-800">{item.category}</span>
                        <span className="font-mono font-semibold tabular-nums text-slate-900">
                          €{item.amountEur.toLocaleString()} ({item.sharePct}%)
                        </span>
                      </div>
                      <div className="h-2 rounded-full bg-slate-100">
                        <div
                          className="h-2 rounded-full bg-slate-900"
                          style={{ width: `${item.sharePct}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </section>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

function KpiCard({
  label,
  value,
  sub,
  highlight,
}: {
  label: string;
  value: string;
  sub: string;
  highlight?: boolean;
}) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4">
      <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">{label}</p>
      <p
        className={`mt-1 font-mono text-2xl font-bold tabular-nums ${
          highlight ? "text-emerald-700" : "text-slate-900"
        }`}
      >
        {value}
      </p>
      <p className="mt-1 text-[11px] text-slate-500">{sub}</p>
    </div>
  );
}
