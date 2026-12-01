import React from "react";
import { FileDiff } from "lucide-react";

export default function TextDiffViewer({ audit }) {
  if (!audit) return null;

  const segments = audit.token_diff?.segments || [];
  const officialText = audit.matched_notice?.official_text;
  const rawText = audit.raw_text || "";
  const isKannada = audit.language === "KN" || audit.language === "MIXED";

  return (
    <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 bg-slate-50/80 px-4 py-2.5">
        <div className="flex items-center gap-2">
          <FileDiff className="h-4 w-4 text-slate-600" />
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700">
            Phrase-Level Mutation Diff
          </h4>
        </div>
        {isKannada && (
          <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-medium text-indigo-700">
            Cross-lingual EN ↔ KN audit
          </span>
        )}
      </div>

      <div className="grid gap-4 p-4 md:grid-cols-2">
        {/* Official source baseline */}
        <div className="rounded-lg border border-slate-200 bg-slate-50/70 p-3">
          <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            Official Trusted Notice
          </div>
          {officialText ? (
            <p className="text-xs leading-relaxed text-slate-700">
              {isKannada
                ? officialText
                : segments.map((seg, idx) => {
                    if (seg.type === "equal" && seg.official) {
                      return (
                        <span key={idx} className="mr-1">
                          {seg.official}
                        </span>
                      );
                    }
                    if ((seg.type === "replace" || seg.type === "delete") && seg.official) {
                      return (
                        <span
                          key={idx}
                          className="mr-1 rounded bg-emerald-100 px-1 py-0.5 font-medium text-emerald-900"
                        >
                          {seg.official}
                        </span>
                      );
                    }
                    return null;
                  })}
            </p>
          ) : (
            <p className="text-xs italic text-slate-500">
              No matching official notice exists in the trusted registry for comparison.
            </p>
          )}
        </div>

        {/* Forwarded text with mutated spans highlighted */}
        <div className="rounded-lg border border-slate-200 bg-white p-3">
          <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            Submitted Forward (Altered Tokens Highlighted)
          </div>
          {!officialText || isKannada ? (
            <p className="text-xs leading-relaxed text-slate-800">{rawText}</p>
          ) : (
            <p className="text-xs leading-relaxed text-slate-800">
              {segments.map((seg, idx) => {
                if (seg.type === "equal" && seg.forwarded) {
                  return (
                    <span key={idx} className="mr-1">
                      {seg.forwarded}
                    </span>
                  );
                }
                if ((seg.type === "replace" || seg.type === "insert") && seg.forwarded) {
                  return (
                    <span
                      key={idx}
                      className="mr-1 rounded bg-rose-100 px-1 py-0.5 font-medium text-rose-900 underline decoration-rose-400 decoration-wavy"
                    >
                      {seg.forwarded}
                    </span>
                  );
                }
                return null;
              })}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
