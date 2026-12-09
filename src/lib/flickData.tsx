import { createContext, useContext, useState, type ReactNode } from "react";

export const IMPROVE_STEPS = [
  "Suggested",
  "Voting",
  "Under review",
  "Approved",
  "In progress",
  "Done",
] as const;

export type Proposal = {
  id: number;
  title: string;
  desc: string;
  kind: "Suggestion" | "Problem";
  votes: number;
  voted: boolean;
  step: number;
  capexEur: number;
};

export type LedgerEntry = {
  id: string;
  date: string;
  category: "B2B SaaS" | "Hardware" | "B2C Subs" | "Maintenance" | "Savings";
  entity: string;
  description: string;
  amountEur: number; // positive = inflow/saving, negative = expense
  status: "Paid" | "Pending" | "Overdue";
};

export type AccessLogEntry = {
  id: string;
  timestamp: string;
  residentCode: string; // GDPR-minimized identifier
  node: string;
  action: "Unlocked" | "Locked" | "Gate Opened";
  method: "Smartphone NFC" | "NFC Key Card";
};

export type FoodItem = {
  id: string;
  name: string;
  date: string;
};

export type PlanId = "free" | "eco" | "smart" | "bundle";

export const PLANS: Array<{
  id: PlanId;
  name: string;
  priceEur: number;
  tagline: string;
  features: string[];
}> = [
  {
    id: "free",
    name: "Core Access",
    priceEur: 0,
    tagline: "Included free via your building",
    features: [
      "NFC front door, garage gate & bike room",
      "Basic municipal trash collection alerts",
      "Flick Improve community voting",
    ],
  },
  {
    id: "eco",
    name: "Eco & Kitchen",
    priceEur: 2.99,
    tagline: "Cut waste & recycle effortlessly",
    features: [
      "AI Spanish-bin waste camera scanner",
      "Smart fridge best-before alerts",
      "Monthly household CO₂ impact report",
    ],
  },
  {
    id: "smart",
    name: "Smart Home",
    priceEur: 3.99,
    tagline: "Automated comfort & guest access",
    features: [
      "Smart curtain & lighting schedules",
      "Temporary NFC keys for family & guests",
      "Energy usage optimization",
    ],
  },
  {
    id: "bundle",
    name: "Smart Living+",
    priceEur: 5.99,
    tagline: "All Flick modules unlocked",
    features: [
      "Everything in Eco & Kitchen + Smart Home",
      "Priority shared-space bookings",
      "Flick Flowers AI plant care included",
    ],
  },
];

export const D2C_ADDONS = [
  {
    id: "curtain-motor",
    name: "Flick Smart Curtain Motor",
    priceEur: 65,
    spec: "Retrofit rail drive · USB-C · Silent",
  },
  {
    id: "light-switch",
    name: "Flick Smart Light Switch",
    priceEur: 25,
    spec: "EU 86mm flush mount · Dimmer ready",
  },
  {
    id: "extra-bike-lock",
    name: "Extra NFC Bike Lock",
    priceEur: 69,
    spec: "Hardened steel · Smartphone + NFC card",
  },
] as const;

export const PILOT_BUDGET_ITEMS = [
  { category: "Mobile App, Cloud & AI MVP", amountEur: 25000, sharePct: 29.4 },
  { category: "Initial NFC Hardware & Bike Locks", amountEur: 22000, sharePct: 25.9 },
  { category: "Company Reg., Legal & GDPR", amountEur: 10000, sharePct: 11.8 },
  { category: "Pilot Installation & Installers", amountEur: 8000, sharePct: 9.4 },
  { category: "B2B Sales, Marketing & Incentives", amountEur: 10000, sharePct: 11.8 },
  { category: "Cloud Hosting, Ops & Contingency", amountEur: 10000, sharePct: 11.8 },
] as const;

function daysFromToday(offset: number): string {
  const d = new Date();
  d.setDate(d.getDate() + offset);
  return d.toISOString().slice(0, 10);
}

function nowTimeString(): string {
  return new Date().toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

const INITIAL_PROPOSALS: Proposal[] = [
  {
    id: 1,
    title: "Secure NFC bicycle parking (Courtyard B)",
    desc: "Lockable 16-bay NFC bike room with e-bike charging sockets.",
    kind: "Suggestion",
    votes: 142,
    voted: false,
    step: 4,
    capexEur: 2400,
  },
  {
    id: 2,
    title: "Planter boxes on the courtyard terrace",
    desc: "Shared raised herb beds for residents on the rooftop deck.",
    kind: "Suggestion",
    votes: 64,
    voted: false,
    step: 1,
    capexEur: 680,
  },
  {
    id: 3,
    title: "Broken LED fixtures in garage level -1",
    desc: "Three motion-sensor ceiling lights near bay 12–18 are out.",
    kind: "Problem",
    votes: 37,
    voted: false,
    step: 2,
    capexEur: 240,
  },
];

const INITIAL_LEDGER: LedgerEntry[] = [
  {
    id: "INV-2026-101",
    date: "2026-12-01",
    category: "B2B SaaS",
    entity: "Comunidad Residencial Diagonal",
    description: "Monthly Admin SaaS (120 apts × €1.00)",
    amountEur: 120,
    status: "Paid",
  },
  {
    id: "INV-2026-102",
    date: "2026-12-02",
    category: "B2C Subs",
    entity: "Resident Modules (41 active users)",
    description: "24 Eco (€2.99) · 9 Smart (€3.99) · 8 Living+ (€5.99)",
    amountEur: 155.59,
    status: "Paid",
  },
  {
    id: "INV-2026-103",
    date: "2026-12-03",
    category: "Hardware",
    entity: "Flick Hardware — Phase 1 Install",
    description: "Building NFC Kit (amortized monthly share, €2,400/24m)",
    amountEur: -100,
    status: "Paid",
  },
  {
    id: "INV-2026-104",
    date: "2026-12-04",
    category: "Hardware",
    entity: "Resident Starter Packs (12 new units)",
    description: "NFC Bike Lock + 2 Key Cards (12 × €45 rev / €20 COGS)",
    amountEur: 300,
    status: "Paid",
  },
  {
    id: "INV-2026-105",
    date: "2026-12-05",
    category: "Maintenance",
    entity: "ElectroBCN Instalaciones SL",
    description: "Garage level -1 motion sensor inspection",
    amountEur: -145,
    status: "Pending",
  },
  {
    id: "INV-2026-106",
    date: "2026-12-06",
    category: "Savings",
    entity: "Building Operations Audit",
    description: "Eliminated physical key re-cuts & smart common-area lighting",
    amountEur: 320,
    status: "Paid",
  },
  {
    id: "INV-2026-107",
    date: "2026-12-07",
    category: "Maintenance",
    entity: "Fontanería Eixample",
    description: "Scheduled kitchen riser valve preventive check",
    amountEur: -95,
    status: "Overdue",
  },
];

const INITIAL_LOGS: AccessLogEntry[] = [
  {
    id: "LOG-904",
    timestamp: "08:42:11",
    residentCode: "RES-4B",
    node: "BIKE-LOCKER-B · Bay 04",
    action: "Unlocked",
    method: "Smartphone NFC",
  },
  {
    id: "LOG-903",
    timestamp: "08:19:04",
    residentCode: "RES-2A",
    node: "MAIN-DOOR-01",
    action: "Unlocked",
    method: "NFC Key Card",
  },
  {
    id: "LOG-902",
    timestamp: "07:55:38",
    residentCode: "RES-6C",
    node: "GARAGE-GATE-01",
    action: "Gate Opened",
    method: "Smartphone NFC",
  },
  {
    id: "LOG-901",
    timestamp: "07:31:15",
    residentCode: "RES-1D",
    node: "BIKE-LOCKER-B · Bay 11",
    action: "Unlocked",
    method: "Smartphone NFC",
  },
];

type FlickContextValue = {
  // Smart home state (Resident)
  doorOpen: boolean;
  toggleDoor: () => void;
  gateOpening: boolean;
  triggerGate: () => void;
  lightsOn: boolean;
  lightLevel: number;
  setLightsOn: (v: boolean) => void;
  setLightLevel: (v: number) => void;
  curtainPct: number;
  setCurtainPct: (v: number) => void;

  // Bike locker NFC state (shared across Resident, Manager, 3D)
  bikeLocked: boolean;
  bikeScanning: boolean;
  triggerBikeNfc: () => void;

  // Proposals (shared across Resident Improve & Manager Governance)
  proposals: Proposal[];
  toggleVote: (id: number) => void;
  addProposal: (title: string, desc: string, kind: Proposal["kind"]) => void;
  advanceProposalStep: (id: number) => void;

  // Eco & Food
  foods: FoodItem[];
  addFood: (name: string, date: string) => void;
  removeFood: (id: string) => void;
  markFoodSaved: (id: string) => void;
  savedFoodKg: number;
  scansCount: number;
  incrementScans: () => void;

  // Subscriptions & D2C add-ons
  activePlan: PlanId;
  setActivePlan: (p: PlanId) => void;
  purchasedAddons: string[];
  orderAddon: (addonId: string, name: string, priceEur: number) => void;

  // Manager Financials & Access Logs
  ledger: LedgerEntry[];
  addLedgerEntry: (entry: Omit<LedgerEntry, "id">) => void;
  markLedgerPaid: (id: string) => void;
  accessLogs: AccessLogEntry[];
};

const FlickContext = createContext<FlickContextValue | null>(null);

export function FlickProvider({ children }: { children: ReactNode }) {
  const [doorOpen, setDoorOpen] = useState(false);
  const [gateOpening, setGateOpening] = useState(false);
  const [lightsOn, setLightsOn] = useState(true);
  const [lightLevel, setLightLevel] = useState(75);
  const [curtainPct, setCurtainPct] = useState(35);

  const [bikeLocked, setBikeLocked] = useState(true);
  const [bikeScanning, setBikeScanning] = useState(false);
  const [proposals, setProposals] = useState<Proposal[]>(INITIAL_PROPOSALS);
  const [ledger, setLedger] = useState<LedgerEntry[]>(INITIAL_LEDGER);
  const [accessLogs, setAccessLogs] = useState<AccessLogEntry[]>(INITIAL_LOGS);

  const [foods, setFoods] = useState<FoodItem[]>(() => [
    { id: "f1", name: "Chicken fillet", date: daysFromToday(1) },
    { id: "f2", name: "Fresh milk", date: daysFromToday(3) },
    { id: "f3", name: "Greek yoghurt", date: daysFromToday(6) },
  ]);
  const [savedFoodKg, setSavedFoodKg] = useState(3.4);
  const [scansCount, setScansCount] = useState(28);
  const [activePlan, setActivePlan] = useState<PlanId>("eco");
  const [purchasedAddons, setPurchasedAddons] = useState<string[]>([]);

  const pushLog = (node: string, action: AccessLogEntry["action"]) => {
    setAccessLogs((prev) => [
      {
        id: `LOG-${905 + prev.length}`,
        timestamp: nowTimeString(),
        residentCode: "RES-4B",
        node,
        action,
        method: "Smartphone NFC",
      },
      ...prev.slice(0, 14),
    ]);
  };

  const toggleDoor = () => {
    setDoorOpen((prev) => {
      const next = !prev;
      pushLog("MAIN-DOOR-01", next ? "Unlocked" : "Locked");
      return next;
    });
  };

  const triggerGate = () => {
    if (gateOpening) return;
    setGateOpening(true);
    pushLog("GARAGE-GATE-01", "Gate Opened");
    setTimeout(() => setGateOpening(false), 2400);
  };

  const triggerBikeNfc = () => {
    if (bikeScanning) return;
    setBikeScanning(true);
    setTimeout(() => {
      setBikeLocked((prev) => {
        const nextLocked = !prev;
        pushLog("BIKE-LOCKER-B · Bay 04", nextLocked ? "Locked" : "Unlocked");
        return nextLocked;
      });
      setBikeScanning(false);
    }, 900);
  };

  const toggleVote = (id: number) => {
    setProposals((list) =>
      list.map((p) =>
        p.id === id ? { ...p, voted: !p.voted, votes: p.votes + (p.voted ? -1 : 1) } : p,
      ),
    );
  };

  const addProposal = (title: string, desc: string, kind: Proposal["kind"]) => {
    if (!title.trim()) return;
    setProposals((list) => [
      {
        id: Date.now(),
        title: title.trim(),
        desc: desc.trim(),
        kind,
        votes: 1,
        voted: true,
        step: kind === "Problem" ? 2 : 1,
        capexEur: kind === "Problem" ? 300 : 950,
      },
      ...list,
    ]);
  };

  const advanceProposalStep = (id: number) => {
    setProposals((list) =>
      list.map((p) =>
        p.id === id ? { ...p, step: Math.min(IMPROVE_STEPS.length - 1, p.step + 1) } : p,
      ),
    );
  };

  const addFood = (name: string, date: string) => {
    if (!name.trim() || !date) return;
    setFoods((f) => [...f, { id: `f-${Date.now()}`, name: name.trim(), date }]);
  };

  const removeFood = (id: string) => {
    setFoods((f) => f.filter((item) => item.id !== id));
  };

  const markFoodSaved = (id: string) => {
    setFoods((f) => f.filter((item) => item.id !== id));
    setSavedFoodKg((kg) => Number((kg + 0.4).toFixed(1)));
  };

  const incrementScans = () => setScansCount((c) => c + 1);

  const addLedgerEntry = (entry: Omit<LedgerEntry, "id">) => {
    setLedger((prev) => [
      {
        ...entry,
        id: `INV-2026-${108 + prev.length}`,
      },
      ...prev,
    ]);
  };

  const markLedgerPaid = (id: string) => {
    setLedger((prev) =>
      prev.map((row) => (row.id === id ? { ...row, status: "Paid" } : row)),
    );
  };

  const orderAddon = (addonId: string, name: string, priceEur: number) => {
    if (purchasedAddons.includes(addonId)) return;
    setPurchasedAddons((prev) => [...prev, addonId]);
    addLedgerEntry({
      date: new Date().toISOString().slice(0, 10),
      category: "Hardware",
      entity: "Apt 4B (In-App D2C)",
      description: `D2C Add-on: ${name}`,
      amountEur: priceEur,
      status: "Paid",
    });
  };

  return (
    <FlickContext.Provider
      value={{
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
        proposals,
        toggleVote,
        addProposal,
        advanceProposalStep,
        foods,
        addFood,
        removeFood,
        markFoodSaved,
        savedFoodKg,
        scansCount,
        incrementScans,
        activePlan,
        setActivePlan,
        purchasedAddons,
        orderAddon,
        ledger,
        addLedgerEntry,
        markLedgerPaid,
        accessLogs,
      }}
    >
      {children}
    </FlickContext.Provider>
  );
}

export function useFlick() {
  const ctx = useContext(FlickContext);
  if (!ctx) throw new Error("useFlick must be used inside FlickProvider");
  return ctx;
}
