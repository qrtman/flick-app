import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { ThumbsUp, Plus } from "lucide-react";

export const Route = createFileRoute("/improve")({
  component: Improve,
});

const STEPS = ["Suggested", "Voting", "Under review", "Approved", "In progress", "Done"];

type Proposal = {
  id: number;
  title: string;
  desc: string;
  kind: "Suggestion" | "Problem";
  votes: number;
  voted: boolean;
  step: number;
};

const START: Proposal[] = [
  {
    id: 1,
    title: "Secure bicycle parking",
    desc: "Lockable NFC bike room with e-bike charging lockers in courtyard B.",
    kind: "Suggestion",
    votes: 142,
    voted: false,
    step: 4,
  },
  {
    id: 2,
    title: "Broken lighting in the garage",
    desc: "Three lights on level -1 have been out for a week.",
    kind: "Problem",
    votes: 37,
    voted: false,
    step: 2,
  },
  {
    id: 3,
    title: "Planter boxes on the courtyard terrace",
    desc: "Shared raised beds for residents who want to grow herbs and plants.",
    kind: "Suggestion",
    votes: 64,
    voted: false,
    step: 1,
  },
];

function Improve() {
  const [list, setList] = useState(START);
  const [title, setTitle] = useState("");
  const [desc, setDesc] = useState("");
  const [kind, setKind] = useState<Proposal["kind"]>("Suggestion");

  const vote = (id: number) =>
    setList((l) =>
      l.map((p) => (p.id === id ? { ...p, voted: !p.voted, votes: p.votes + (p.voted ? -1 : 1) } : p)),
    );

  const add = (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    setList((l) => [
      { id: Date.now(), title, desc, kind, votes: 1, voted: true, step: kind === "Problem" ? 2 : 1 },
      ...l,
    ]);
    setTitle("");
    setDesc("");
  };

  return (
    <main className="mx-auto max-w-6xl px-5 py-12">
      <h1 className="font-display text-5xl font-semibold">Flick Improve</h1>
      <p className="mt-3 max-w-xl text-muted-foreground">
        Report problems or suggest improvements. Your neighbors vote and you follow every step until
        property management completes it.
      </p>
      <div className="mt-10 grid gap-8 md:grid-cols-[1fr_2fr]">
        <form onSubmit={add} className="h-fit space-y-3 rounded-3xl bg-secondary p-6">
          <h2 className="text-lg font-semibold">New case</h2>
          <div className="flex gap-2">
            {(["Suggestion", "Problem"] as const).map((k) => (
              <button
                type="button"
                key={k}
                onClick={() => setKind(k)}
                className={`flex-1 rounded-full py-2 text-sm font-semibold ${kind === k ? "bg-primary text-primary-foreground" : "bg-background"}`}
              >
                {k}
              </button>
            ))}
          </div>
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Title"
            className="w-full rounded-xl border bg-background px-4 py-3"
          />
          <textarea
            value={desc}
            onChange={(e) => setDesc(e.target.value)}
            placeholder="Describe briefly"
            rows={3}
            className="w-full rounded-xl border bg-background px-4 py-3"
          />
          <button className="flex w-full items-center justify-center gap-2 rounded-full bg-accent py-3 font-semibold text-accent-foreground">
            <Plus className="size-4" />
            Submit
          </button>
        </form>
        <div className="space-y-4">
          {[...list]
            .sort((a, b) => b.votes - a.votes)
            .map((p) => (
              <article key={p.id} className="rounded-3xl border bg-card p-6">
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${p.kind === "Problem" ? "bg-destructive/15 text-destructive" : "bg-secondary"}`}
                    >
                      {p.kind}
                    </span>
                    <h3 className="mt-2 text-xl font-semibold">{p.title}</h3>
                    <p className="text-muted-foreground">{p.desc}</p>
                  </div>
                  <button
                    onClick={() => vote(p.id)}
                    className={`flex shrink-0 flex-col items-center rounded-2xl px-4 py-2 font-semibold ${p.voted ? "bg-primary text-primary-foreground" : "bg-secondary"}`}
                  >
                    <ThumbsUp className="size-4" />
                    {p.votes}
                  </button>
                </div>
                <ol className="mt-5 flex gap-1">
                  {STEPS.map((s, i) => (
                    <li key={s} className="flex-1">
                      <div className={`h-1.5 rounded-full ${i <= p.step ? "bg-accent" : "bg-muted"}`} />
                      <span
                        className={`mt-1 block text-[11px] ${i === p.step ? "font-semibold" : "text-muted-foreground"}`}
                      >
                        {s}
                      </span>
                    </li>
                  ))}
                </ol>
              </article>
            ))}
        </div>
      </div>
    </main>
  );
}
