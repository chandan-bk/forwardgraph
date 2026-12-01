import React, { useState } from "react";
import { Copy, Check, MessageSquareShare } from "lucide-react";

export default function ReplyCard({ replyCards }) {
  const [activeTab, setActiveTab] = useState("english");
  const [copied, setCopied] = useState(false);

  if (!replyCards) return null;

  const message =
    activeTab === "kannada" ? replyCards.kannada : replyCards.english;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message);
      setCopied(true);
      setTimeout(() => setCopied(false), 2200);
    } catch {
      // Fallback for restricted clipboard contexts
      const textarea = document.createElement("textarea");
      textarea.value = message;
      document.body.appendChild(textarea);
      textarea.select();
      document.execCommand("copy");
      document.body.removeChild(textarea);
      setCopied(true);
      setTimeout(() => setCopied(false), 2200);
    }
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 bg-slate-50/80 px-4 py-2.5">
        <div className="flex items-center gap-2">
          <MessageSquareShare className="h-4 w-4 text-emerald-600" />
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700">
            Bilingual WhatsApp Correction Card
          </h4>
        </div>

        <div className="flex items-center gap-2">
          <div className="inline-flex rounded-lg border border-slate-200 bg-white p-0.5 text-xs">
            <button
              type="button"
              onClick={() => setActiveTab("english")}
              className={`rounded-md px-2.5 py-1 font-semibold transition ${
                activeTab === "english"
                  ? "bg-slate-900 text-white"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              English
            </button>
            <button
              type="button"
              onClick={() => setActiveTab("kannada")}
              className={`rounded-md px-2.5 py-1 font-semibold transition ${
                activeTab === "kannada"
                  ? "bg-slate-900 text-white"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              ಕನ್ನಡ
            </button>
          </div>

          <button
            type="button"
            onClick={handleCopy}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              copied
                ? "bg-emerald-600 text-white"
                : "bg-emerald-50 text-emerald-800 border border-emerald-200 hover:bg-emerald-100"
            }`}
          >
            {copied ? (
              <>
                <Check className="h-3.5 w-3.5" />
                <span>Copied for WhatsApp!</span>
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5" />
                <span>Copy for WhatsApp</span>
              </>
            )}
          </button>
        </div>
      </div>

      <div className="p-4">
        <pre className="whitespace-pre-wrap rounded-lg border border-emerald-100 bg-emerald-50/40 p-3.5 font-sans text-xs leading-relaxed text-slate-800">
          {message}
        </pre>
      </div>
    </div>
  );
}
