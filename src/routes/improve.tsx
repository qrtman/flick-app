import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { ThumbsUp, Plus, X } from "lucide-react";
import { IMPROVE_STEPS, useFlick, type Proposal } from "../lib/flickData";

export const Route = createFileRoute("/improve")({
  component: Improve,
});

function Improve() {
  const { proposals, toggleVote, addProposal } = useFlick();
  const [composerOpen, setComposerOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [desc, setDesc] = useState("");
  const [kind, setKind] = useState<Proposal["kind"]>("Suggestion");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    addProposal(title, desc, kind);
    setTitle("");
    setDesc("");
    setComposerOpen(false);
  };

  return (
    <main className="space-y-4">
      <div className="flex items-start justify-between gap-2">
        <div>
          <h1 className="font-display text-2xl font-semibold">Flick Improve</h1>
          <p className="text-xs text-muted-foreground">
            Vote on upgrades and track property management milestones.
          </p>
        </div>
        <button
          onClick={() => setComposerOpen((v) => !v)}
          className="inline-flex shrink-0 items-center gap-1 rounded-full bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground"
        >
          {composerOpen ? <X className="size-3.5" /> : <Plus className="size-3.5" />}
          {composerOpen ? "Close" : "New"}
        </button>
      </div>

      {composerOpen && (
        <form onSubmit={handleSubmit} className="space-y-2.5 rounded-2xl border bg-card p-4">
          <div className="grid grid-cols-2 gap-1.5">
            {(["Suggestion", "Problem"] as const).map((k) => (
              <button
                type="button"
                key={k}
                onClick={() => setKind(k)}
                className={`rounded-xl py-1.5 text-xs font-semibold ${
                  kind === k ? "bg-primary text-primary-foreground" : "bg-secondary"
                }`}
              >
                {k}
              </button>
            ))}
          </div>
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Proposal or issue title"
            className="w-full rounded-xl border bg-background px-3 py-2 text-xs"
          />
          <textarea
            value={desc}
            onChange={(e) => setDesc(e.target.value)}
            placeholder="Describe briefly for neighbors & management"
            rows={2}
            className="w-full rounded-xl border bg-background px-3 py-2 text-xs"
          />
          <button className="w-full rounded-xl bg-accent py-2 text-xs font-semibold text-accent-foreground">
            Publish to Building Feed
          </button>
        </form>
      )}

      <div className="space-y-3">
        {[...proposals]
          .sort((a, b) => b.votes - a.votes)
          .map((p) => (
            <article key={p.id} className="rounded-2xl border bg-card p-4">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-1.5">
                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                        p.kind === "Problem"
                          ? "bg-destructive/15 text-destructive"
                          : "bg-secondary text-secondary-foreground"
                      }`}
                    >
                      {p.kind}
                    </span>
                    <span className="font-mono text-[10px] text-muted-foreground">
                      Est. €{p.capexEur.toLocaleString()}
                    </span>
                  </div>
                  <h2 className="mt-1.5 text-sm font-semibold leading-snug">{p.title}</h2>
                  <p className="mt-0.5 text-xs text-muted-foreground">{p.desc}</p>
                </div>
                <button
                  onClick={() => toggleVote(p.id)}
                  className={`flex shrink-0 flex-col items-center rounded-xl px-3 py-1.5 font-mono text-xs font-semibold transition ${
                    p.voted ? "bg-primary text-primary-foreground" : "bg-secondary"
                  }`}
                >
                  <ThumbsUp className="size-3.5" />
                  <span>{p.votes}</span>
                </button>
              </div>

              <div className="mt-3.5">
                <div className="flex items-center justify-between text-[10px]">
                  <span className="font-semibold text-primary">
                    Stage {p.step + 1}/6 · {IMPROVE_STEPS[p.step]}
                  </span>
                  <span className="text-muted-foreground">Synced with Erik (Admin)</span>
                </div>
                <ol className="mt-1.5 grid grid-cols-6 gap-1">
                  {IMPROVE_STEPS.map((s, i) => (
                    <li
                      key={s}
                      title={s}
                      className={`h-1.5 rounded-full ${i <= p.step ? "bg-accent" : "bg-muted"}`}
                    />
                  ))}
                </ol>
              </div>
            </article>
          ))}
      </div>
    </main>
  );
}
