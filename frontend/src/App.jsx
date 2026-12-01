import React, { useEffect, useState, useCallback } from "react";
import { Shield, RotateCcw, Languages, AlertCircle } from "lucide-react";
import {
  analyzeForward,
  fetchGraph,
  fetchNotices,
  fetchVariant,
  resetDemoData,
} from "./api/client";
import IntakePanel from "./components/IntakePanel";
import AuditTable from "./components/AuditTable";
import TextDiffViewer from "./components/TextDiffViewer";
import MutationGraph from "./components/MutationGraph";
import ReplyCard from "./components/ReplyCard";

export default function App() {
  const [notices, setNotices] = useState([]);
  const [activeNoticeId, setActiveNoticeId] = useState("KAR-SSP-2026");
  const [graphData, setGraphData] = useState(null);
  const [selectedVariantId, setSelectedVariantId] = useState(null);
  const [activeAudit, setActiveAudit] = useState(null);
  const [inputText, setInputText] = useState("");
  const [analyzing, setAnalyzing] = useState(false);
  const [resetting, setResetting] = useState(false);
  const [error, setError] = useState("");
  const [toast, setToast] = useState("");

  const showToast = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(""), 2800);
  };

  const loadNoticeAndVariant = useCallback(async (noticeId, preferredVariantId = null) => {
    const [noticesRes, graphRes] = await Promise.all([
      fetchNotices(),
      fetchGraph(noticeId),
    ]);
    setNotices(noticesRes.notices || []);
    setGraphData(graphRes);

    const variantNodes = (graphRes.nodes || []).filter((n) => n.id !== "ROOT");
    const targetVariantId =
      preferredVariantId ||
      (variantNodes.length > 0 ? variantNodes[variantNodes.length - 1].id : null);

    if (targetVariantId) {
      const detail = await fetchVariant(targetVariantId);
      setSelectedVariantId(targetVariantId);
      setActiveAudit(detail);
    } else {
      setSelectedVariantId(null);
      setActiveAudit(null);
    }
  }, []);

  useEffect(() => {
    loadNoticeAndVariant("KAR-SSP-2026").catch((err) => {
      setError(err.message || "Failed to connect to ForwardGraph API.");
    });
  }, [loadNoticeAndVariant]);

  const handleSelectNotice = async (noticeId) => {
    setError("");
    setActiveNoticeId(noticeId);
    try {
      await loadNoticeAndVariant(noticeId);
    } catch (err) {
      setError(err.message || "Failed to load notice graph.");
    }
  };

  const handleSelectVariant = async (variantId) => {
    setError("");
    try {
      const detail = await fetchVariant(variantId);
      setSelectedVariantId(variantId);
      setActiveAudit(detail);
    } catch (err) {
      setError(err.message || "Failed to load variant details.");
    }
  };

  const handleAnalyze = async (textToAnalyze) => {
    setError("");
    setAnalyzing(true);
    try {
      const result = await analyzeForward(textToAnalyze);
      setActiveAudit(result);
      setSelectedVariantId(result.variant_id);

      const noticesRes = await fetchNotices();
      setNotices(noticesRes.notices || []);

      if (result.matched_notice?.notice_id) {
        const matchedId = result.matched_notice.notice_id;
        setActiveNoticeId(matchedId);
        const graphRes = await fetchGraph(matchedId);
        setGraphData(graphRes);
      }
      showToast(`Audit complete: ${result.overall_verdict}`);
    } catch (err) {
      setError(err.message || "Analysis failed.");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleReset = async () => {
    setError("");
    setResetting(true);
    try {
      await resetDemoData();
      setInputText("");
      setActiveNoticeId("KAR-SSP-2026");
      await loadNoticeAndVariant("KAR-SSP-2026");
      showToast("Demo database reset to clean baseline.");
    } catch (err) {
      setError(err.message || "Failed to reset demo data.");
    } finally {
      setResetting(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Header Bar */}
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-[1440px] flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-900 text-white shadow-sm">
              <Shield className="h-5 w-5 text-indigo-400" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-lg font-bold tracking-tight text-slate-900">
                  ForwardGraph
                </h1>
                <span className="rounded-full bg-indigo-50 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-indigo-700 border border-indigo-200">
                  Open Innovation
                </span>
              </div>
              <p className="text-xs text-slate-500">
                Deterministic Mutation-Aware Public Notice Auditor
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <div className="inline-flex items-center gap-1.5 rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-semibold text-slate-700">
              <Languages className="h-3.5 w-3.5 text-indigo-600" />
              <span>EN</span>
              <span className="text-slate-300">/</span>
              <span>ಕನ್ನಡ (KN)</span>
            </div>

            <button
              type="button"
              onClick={handleReset}
              disabled={resetting}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50 disabled:opacity-50"
            >
              <RotateCcw
                className={`h-3.5 w-3.5 ${resetting ? "animate-spin" : ""}`}
              />
              <span>Reset Demo Data</span>
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-[1440px] space-y-4 px-4 py-4 sm:px-6">
        {toast && (
          <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2 text-xs font-semibold text-emerald-800 shadow-sm">
            {toast}
          </div>
        )}

        {error && (
          <div className="flex items-center gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-semibold text-rose-800">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Official Notices Selector Strip */}
        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
          {notices.map((n) => {
            const isActive = n.notice_id === activeNoticeId;
            return (
              <button
                key={n.notice_id}
                type="button"
                onClick={() => handleSelectNotice(n.notice_id)}
                className={`rounded-xl border p-3 text-left transition ${
                  isActive
                    ? "border-indigo-600 bg-indigo-50/50 ring-1 ring-indigo-500/30 shadow-sm"
                    : "border-slate-200 bg-white hover:border-slate-300"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[11px] font-bold text-indigo-700">
                    {n.notice_id}
                  </span>
                  <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-600">
                    {n.category}
                  </span>
                </div>
                <div className="mt-1 line-clamp-1 text-xs font-semibold text-slate-900">
                  {n.title}
                </div>
                <div className="mt-1.5 flex items-center gap-2 text-[11px] text-slate-500">
                  <span>{n.variant_count} variants</span>
                  <span>·</span>
                  <span className="font-semibold text-rose-600">
                    {n.contradicted_count} mutated
                  </span>
                </div>
              </button>
            );
          })}
        </div>

        {/* Intake Panel */}
        <IntakePanel
          inputText={inputText}
          onChangeText={setInputText}
          onAnalyze={handleAnalyze}
          loading={analyzing}
        />

        {/* Main 2-Column Investigative Workbench */}
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
          {/* Center Audit + Diff + Reply Cards */}
          <div className="space-y-4 lg:col-span-7">
            <AuditTable audit={activeAudit} />
            <TextDiffViewer audit={activeAudit} />
            <ReplyCard replyCards={activeAudit?.reply_cards} />
          </div>

          {/* Right Lineage Graph */}
          <div className="lg:col-span-5">
            <MutationGraph
              graphData={graphData}
              selectedVariantId={selectedVariantId}
              onSelectVariant={handleSelectVariant}
            />
          </div>
        </div>
      </main>
    </div>
  );
}
