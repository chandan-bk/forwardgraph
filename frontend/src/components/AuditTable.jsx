import React from "react";
import {
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  ExternalLink,
  ShieldCheck,
} from "lucide-react";

const VERDICT_CONFIG = {
  "MATCHES SOURCE": {
    banner: "border-emerald-200 bg-emerald-50/90 text-emerald-950",
    badge: "bg-emerald-100 text-emerald-800 border-emerald-300",
    icon: CheckCircle2,
    iconColor: "text-emerald-600",
    label: "MATCHES SOURCE",
  },
  "CONTRADICTS SOURCE": {
    banner: "border-rose-200 bg-rose-50/90 text-rose-950",
    badge: "bg-rose-100 text-rose-800 border-rose-300",
    icon: AlertTriangle,
    iconColor: "text-rose-600",
    label: "CONTRADICTS SOURCE",
  },
  UNVERIFIED: {
    banner: "border-amber-200 bg-amber-50/90 text-amber-950",
    badge: "bg-amber-100 text-amber-800 border-amber-300",
    icon: HelpCircle,
    iconColor: "text-amber-600",
    label: "UNVERIFIED",
  },
};

function VerdictPill({ verdict }) {
  const cfg = VERDICT_CONFIG[verdict] || VERDICT_CONFIG.UNVERIFIED;
  const Icon = cfg.icon;
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold tracking-wide ${cfg.badge}`}
    >
      <Icon className={`h-3 w-3 ${cfg.iconColor}`} />
      <span>{cfg.label}</span>
    </span>
  );
}

export default function AuditTable({ audit }) {
  if (!audit) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500 shadow-sm">
        Select a variant node in the lineage graph or paste a WhatsApp forward above to run a deterministic field-level audit.
      </div>
    );
  }

  const cfg = VERDICT_CONFIG[audit.overall_verdict] || VERDICT_CONFIG.UNVERIFIED;
  const BannerIcon = cfg.icon;
  const simPct = `${(Number(audit.similarity_score || 0) * 100).toFixed(1)}%`;

  return (
    <div className="space-y-4">
      {/* Overall Verdict Banner */}
      <div className={`rounded-xl border p-4 shadow-sm ${cfg.banner}`}>
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="flex items-start gap-3">
            <div className="mt-0.5 rounded-lg bg-white/80 p-2 shadow-sm">
              <BannerIcon className={`h-5 w-5 ${cfg.iconColor}`} />
            </div>
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-bold uppercase tracking-wider">
                  {audit.overall_verdict}
                </span>
                <span className="rounded-full bg-white/80 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                  {audit.language}
                </span>
                <span className="rounded-full bg-white/80 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                  {simPct} Semantic Match
                </span>
              </div>
              <h3 className="mt-1 text-base font-bold text-slate-900">
                {audit.matched_notice
                  ? audit.matched_notice.title
                  : "No Matching Official Notice in Registry"}
              </h3>
              <p className="mt-0.5 text-xs text-slate-700">{audit.reason}</p>
            </div>
          </div>

          {audit.matched_notice && (
            <a
              href={audit.matched_notice.official_url}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-800 shadow-sm transition hover:bg-slate-50"
            >
              <ShieldCheck className="h-3.5 w-3.5 text-indigo-600" />
              <span>{audit.matched_notice.notice_id}</span>
              <ExternalLink className="h-3 w-3 text-slate-400" />
            </a>
          )}
        </div>

        {audit.mutation_tags && audit.mutation_tags.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {audit.mutation_tags.map((tag, idx) => (
              <span
                key={`${tag}-${idx}`}
                className="inline-flex items-center rounded-md border border-rose-200 bg-white/90 px-2 py-0.5 text-xs font-semibold text-rose-700"
              >
                {tag}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Deterministic Field Comparison Table */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 bg-slate-50/80 px-4 py-2.5 flex items-center justify-between">
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700">
            Deterministic Field-Level Audit
          </h4>
          <span className="text-[11px] text-slate-500">
            Rule-verified · Zero LLM verdict guessing
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50/40 text-xs font-semibold text-slate-500">
                <th className="px-4 py-2.5">Field</th>
                <th className="px-4 py-2.5">Official Trusted Record</th>
                <th className="px-4 py-2.5">Submitted Forward</th>
                <th className="px-4 py-2.5">Verdict</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(audit.field_audit || []).map((row) => {
                const isContradict = row.verdict === "CONTRADICTS SOURCE";
                return (
                  <tr
                    key={row.key}
                    className={isContradict ? "bg-rose-50/30" : "bg-white"}
                  >
                    <td className="px-4 py-3 font-medium text-slate-800 whitespace-nowrap">
                      {row.field}
                    </td>
                    <td className="px-4 py-3 text-slate-700">
                      <span className="font-medium text-slate-900">
                        {row.official_value}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <div
                        className={`font-semibold ${
                          isContradict ? "text-rose-700" : "text-slate-800"
                        }`}
                      >
                        {row.forwarded_value}
                      </div>
                      {row.delta_note && (
                        <div
                          className={`mt-0.5 text-xs ${
                            isContradict ? "text-rose-600" : "text-slate-500"
                          }`}
                        >
                          {row.delta_note}
                        </div>
                      )}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <VerdictPill verdict={row.verdict} />
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
