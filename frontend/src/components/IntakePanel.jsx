import React from "react";
import { Search, Sparkles, Loader2, ShieldAlert, Languages, HelpCircle } from "lucide-react";

export const DEMO_CHIPS = [
  {
    id: "demo-en-ssp",
    label: "EN Scam Variant (SSP)",
    badge: "EN",
    tone: "rose",
    icon: ShieldAlert,
    text: "URGENT!! Karnataka SSP Post-Matric Scholarship 2026 increased to Rs 15,000! Last date is 08 December 2026. Apply immediately at https://ssp-karnataka-verify.in",
  },
  {
    id: "demo-kn-ssp",
    label: "Kannada Mutated Variant (SSP)",
    badge: "KN",
    tone: "indigo",
    icon: Languages,
    text: "ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಪೋಸ್ಟ್ ಮೆಟ್ರಿಕ್ ವಿದ್ಯಾರ್ಥಿವೇತನ 2026 ಅರ್ಜಿ ಆಹ್ವಾನಿಸಲಾಗಿದೆ. ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ₹12,500 ಸಹಾಯಧನ ಸಿಗಲಿದೆ. ಕೊನೆಯ ದಿನಾಂಕ 10 December 2026. ಲಿಂಕ್: https://karnataka-scholarship-free.in",
  },
  {
    id: "demo-unverified",
    label: "Unverified Rumor (Mandya)",
    badge: "RUMOR",
    tone: "amber",
    icon: HelpCircle,
    text: "Free electric scooters announced for all engineering students in Mandya starting next week! Forward to 10 groups to register.",
  },
];

export default function IntakePanel({
  inputText,
  onChangeText,
  onAnalyze,
  loading,
}) {
  const handleSubmit = (e) => {
    e.preventDefault();
    if (inputText.trim() && !loading) {
      onAnalyze(inputText.trim());
    }
  };

  const handleChipClick = (chipText) => {
    onChangeText(chipText);
    if (!loading) {
      onAnalyze(chipText);
    }
  };

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Sparkles className="h-4 w-4 text-indigo-600" />
          <h2 className="text-sm font-semibold text-slate-900">
            Forward Intake &amp; Live Demo Inspector
          </h2>
        </div>
        <span className="text-xs text-slate-500">
          Paste English or ಕನ್ನಡ WhatsApp forward
        </span>
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <textarea
          rows={3}
          value={inputText}
          onChange={(e) => onChangeText(e.target.value)}
          placeholder="Paste a forwarded scholarship, recruitment, exam, or welfare notice here (English or ಕನ್ನಡ)..."
          className="w-full rounded-lg border border-slate-300 bg-slate-50/60 px-3.5 py-2.5 text-sm text-slate-900 placeholder-slate-400 transition focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
        />

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-medium text-slate-500">
              Live Demo Test Chips:
            </span>
            {DEMO_CHIPS.map((chip) => {
              const Icon = chip.icon;
              const toneClass =
                chip.tone === "rose"
                  ? "border-rose-200 bg-rose-50 text-rose-800 hover:bg-rose-100"
                  : chip.tone === "indigo"
                  ? "border-indigo-200 bg-indigo-50 text-indigo-800 hover:bg-indigo-100"
                  : "border-amber-200 bg-amber-50 text-amber-800 hover:bg-amber-100";
              return (
                <button
                  key={chip.id}
                  type="button"
                  disabled={loading}
                  onClick={() => handleChipClick(chip.text)}
                  className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium transition disabled:opacity-50 ${toneClass}`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  <span>{chip.label}</span>
                </button>
              );
            })}
          </div>

          <button
            type="submit"
            disabled={loading || !inputText.trim()}
            className="inline-flex items-center gap-2 rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-400"
          >
            {loading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Auditing Forward...</span>
              </>
            ) : (
              <>
                <Search className="h-4 w-4" />
                <span>Verify &amp; Trace Mutations</span>
              </>
            )}
          </button>
        </div>
      </form>
    </section>
  );
}
