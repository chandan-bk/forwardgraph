import React, { useMemo } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  Handle,
  Position,
} from "@xyflow/react";
import { ShieldCheck, AlertTriangle, CheckCircle2, HelpCircle, GitBranch } from "lucide-react";

function OfficialNode({ data }) {
  return (
    <div className="w-64 rounded-xl border-2 border-indigo-600 bg-slate-900 p-3 text-white shadow-lg">
      <div className="flex items-center justify-between gap-2">
        <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-500/20 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-indigo-200">
          <ShieldCheck className="h-3.5 w-3.5 text-indigo-300" />
          Official Truth
        </span>
        <span className="text-[10px] font-semibold text-slate-300">
          {data.notice_id}
        </span>
      </div>
      <div className="mt-2 text-xs font-bold leading-snug text-white">
        {data.title}
      </div>
      <div className="mt-2 flex flex-wrap gap-1.5 text-[10px] text-slate-300">
        {data.amount_inr && (
          <span className="rounded bg-slate-800 px-1.5 py-0.5">
            ₹{Number(data.amount_inr).toLocaleString("en-IN")}
          </span>
        )}
        {data.deadline_display && (
          <span className="rounded bg-slate-800 px-1.5 py-0.5">
            {data.deadline_display}
          </span>
        )}
        <span className="rounded bg-slate-800 px-1.5 py-0.5">
          {data.official_domain}
        </span>
      </div>
      <Handle
        type="source"
        position={Position.Bottom}
        className="!h-2.5 !w-2.5 !bg-indigo-400"
      />
    </div>
  );
}

function VariantNode({ data, selected }) {
  const verdict = data.overall_verdict;
  const styles =
    verdict === "CONTRADICTS SOURCE"
      ? {
          border: selected ? "border-rose-600 ring-2 ring-rose-400/50" : "border-rose-300",
          bg: "bg-rose-50",
          badge: "bg-rose-100 text-rose-800",
          icon: AlertTriangle,
          iconColor: "text-rose-600",
        }
      : verdict === "MATCHES SOURCE"
      ? {
          border: selected ? "border-emerald-600 ring-2 ring-emerald-400/50" : "border-emerald-300",
          bg: "bg-emerald-50",
          badge: "bg-emerald-100 text-emerald-800",
          icon: CheckCircle2,
          iconColor: "text-emerald-600",
        }
      : {
          border: selected ? "border-amber-600 ring-2 ring-amber-400/50" : "border-amber-300",
          bg: "bg-amber-50",
          badge: "bg-amber-100 text-amber-800",
          icon: HelpCircle,
          iconColor: "text-amber-600",
        };

  const Icon = styles.icon;
  const timeLabel = data.submitted_at
    ? new Date(data.submitted_at).toLocaleDateString("en-IN", {
        day: "2-digit",
        month: "short",
      })
    : "";

  return (
    <div
      className={`w-64 rounded-xl border-2 p-3 shadow-sm transition ${styles.border} ${styles.bg}`}
    >
      <Handle
        type="target"
        position={Position.Top}
        className="!h-2.5 !w-2.5 !bg-slate-400"
      />
      <div className="flex items-center justify-between gap-1.5">
        <span
          className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-bold ${styles.badge}`}
        >
          <Icon className={`h-3 w-3 ${styles.iconColor}`} />
          <span>{data.variant_id}</span>
        </span>
        <div className="flex items-center gap-1">
          <span className="rounded bg-white/90 px-1.5 py-0.5 text-[10px] font-bold text-slate-700 border border-slate-200">
            {data.language}
          </span>
          {timeLabel && (
            <span className="text-[10px] text-slate-500">{timeLabel}</span>
          )}
        </div>
      </div>

      <p className="mt-2 line-clamp-2 text-[11px] leading-snug text-slate-800">
        {data.preview_text}
      </p>

      {data.mutation_tags && data.mutation_tags.length > 0 ? (
        <div className="mt-2 flex flex-wrap gap-1">
          {data.mutation_tags.map((tag, i) => (
            <span
              key={`${tag}-${i}`}
              className="rounded bg-rose-600 px-1.5 py-0.5 text-[10px] font-semibold text-white"
            >
              {tag}
            </span>
          ))}
        </div>
      ) : (
        <div className="mt-2">
          <span className="rounded bg-emerald-600 px-1.5 py-0.5 text-[10px] font-semibold text-white">
            No Mutations
          </span>
        </div>
      )}

      <Handle
        type="source"
        position={Position.Bottom}
        className="!h-2.5 !w-2.5 !bg-slate-400"
      />
    </div>
  );
}

const nodeTypes = {
  officialNode: OfficialNode,
  variantNode: VariantNode,
};

export default function MutationGraph({
  graphData,
  selectedVariantId,
  onSelectVariant,
}) {
  const nodes = useMemo(() => {
    return (graphData?.nodes || []).map((node) => ({
      ...node,
      selected: node.id === selectedVariantId,
    }));
  }, [graphData, selectedVariantId]);

  const edges = useMemo(() => {
    return (graphData?.edges || []).map((edge) => ({
      ...edge,
      style: {
        stroke:
          edge.data?.verdict === "CONTRADICTS SOURCE" ? "#e11d48" : "#10b981",
        strokeWidth: 2,
      },
      labelStyle: {
        fill: "#334155",
        fontSize: 10,
        fontWeight: 600,
      },
      labelBgStyle: {
        fill: "#ffffff",
        fillOpacity: 0.9,
      },
    }));
  }, [graphData]);

  const handleNodeClick = (_evt, node) => {
    if (node.id !== "ROOT") {
      onSelectVariant(node.id);
    }
  };

  return (
    <div className="flex h-full min-h-[540px] flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 bg-slate-50/80 px-4 py-2.5">
        <div className="flex items-center gap-2">
          <GitBranch className="h-4 w-4 text-indigo-600" />
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">
            Semantic Similarity &amp; Claim-Mutation Lineage
          </h3>
        </div>
        <span className="text-[11px] font-medium text-slate-500">
          Click any variant node to inspect audit
        </span>
      </div>

      <div className="relative flex-1 bg-slate-50">
        <ReactFlow
          key={graphData?.notice?.notice_id || "empty"}
          nodes={nodes}
          edges={edges}
          nodeTypes={nodeTypes}
          onNodeClick={handleNodeClick}
          fitView
          fitViewOptions={{ padding: 0.22 }}
          proOptions={{ hideAttribution: true }}
        >
          <Background gap={18} size={1} color="#cbd5e1" />
          <Controls showInteractive={false} />
        </ReactFlow>
      </div>

      <div className="border-t border-slate-200 bg-slate-50 px-4 py-2 text-[11px] text-slate-500">
        Graph reflects semantic similarity &amp; claim-edit distance across submitted variants, not private WhatsApp forwarding history.
      </div>
    </div>
  );
}
