import React, { useState } from 'react';
import { Fish, ChevronDown, ChevronUp, Copy, Check, ExternalLink } from 'lucide-react';

/* ── Helper: confidence → colour class ─────────────────────────────────── */
function confidenceColor(conf) {
  if (conf >= 85) return 'bg-emerald-500';
  if (conf >= 60) return 'bg-yellow-500';
  return 'bg-red-400';
}

function confidenceBadgeClass(conf) {
  if (conf >= 85) return 'bg-emerald-500';
  if (conf >= 60) return 'bg-yellow-500';
  return 'bg-red-400';
}

/* ── SkeletonCard — shown while analysis is in-flight ───────────────────── */
function SkeletonCard() {
  return (
    <div className="bg-[#0A1224] rounded-2xl overflow-hidden border border-white/5 shadow-lg animate-pulse">
      <div className="h-44 bg-[#0F1A30]" />
      <div className="p-4 space-y-3">
        <div className="h-2.5 bg-white/10 rounded w-2/3" />
        <div className="h-4 bg-white/10 rounded w-1/2" />
        <div className="h-2 bg-white/5  rounded w-3/4" />
        <div className="flex gap-2 pt-1">
          <div className="h-5 w-16 bg-white/5 rounded" />
          <div className="h-5 w-20 bg-white/5 rounded" />
        </div>
      </div>
    </div>
  );
}

/* ── EmptySlot — placeholder cells when grid is not full ────────────────── */
function EmptySlot({ index }) {
  return (
    <div className="bg-[#0A1224]/80 rounded-2xl overflow-hidden border border-white/5 shadow-lg flex flex-col">
      <div className="relative h-44 w-full bg-[#060D1A] flex items-center justify-center border-b border-white/5">
        <Fish size={40} className="text-white/10" strokeWidth={1} />
      </div>
      <div className="p-4 flex-1 flex flex-col">
        <div className="text-[11px] text-textSecondary mb-1">Species #{index}</div>
        <div className="text-sm font-medium text-textPrimary/40">Awaiting Classification</div>
        <div className="mt-auto pt-4">
          <span className="bg-white/5 text-white/40 text-[10px] font-medium px-2 py-1 rounded inline-block">
            Upload an image
          </span>
        </div>
      </div>
    </div>
  );
}

/* ── ResultCard — a real prediction result ──────────────────────────────── */
function ResultCard({ species, imageUrl, onCardClick }) {
  const [expanded, setExpanded] = useState(false);
  const [copied,   setCopied]   = useState(false);
  const top = species[0]; // primary prediction

  const copyName = () => {
    navigator.clipboard.writeText(top.scientificName);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      onClick={() => onCardClick && onCardClick(top, imageUrl)}
      className={`bg-[#0A1224] rounded-2xl overflow-hidden border border-accentCyan/20 shadow-lg
                  group hover:border-accentCyan/40 transition-all duration-300
                  flex flex-col ${onCardClick ? 'cursor-pointer hover:shadow-accentCyan/10 hover:shadow-lg hover:-translate-y-0.5' : ''}`}
    >
      {/* Image */}
      <div className="relative h-44 w-full overflow-hidden bg-[#061021] shrink-0">
        {imageUrl ? (
          <img
            src={imageUrl}
            alt={top.commonName}
            className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center">
            <Fish size={48} className="text-white/20" strokeWidth={1} />
          </div>
        )}

        {/* Confidence badge */}
        <div className={`absolute top-3 right-3 ${confidenceBadgeClass(top.confidence)} text-white
                         text-[10px] font-bold px-2.5 py-1 rounded-full shadow-md z-10`}>
          {top.confidence}% match
        </div>

        {/* Click-to-expand hint */}
        {onCardClick && (
          <div className="absolute bottom-2 right-2 opacity-0 group-hover:opacity-100
                          transition-opacity duration-200 bg-black/60 backdrop-blur-sm
                          text-white/70 text-[10px] px-2 py-1 rounded-lg flex items-center gap-1">
            <ExternalLink size={9} />
            View details
          </div>
        )}
      </div>

      {/* Card body */}
      <div className="p-4 flex flex-col gap-2 flex-1">
        {/* Scientific name + copy */}
        <div className="flex items-center justify-between gap-2">
          <div className="text-[11px] text-accentCyan font-medium truncate">{top.scientificName}</div>
          <button
            onClick={(e) => { e.stopPropagation(); copyName(); }}
            title="Copy scientific name"
            className="text-textSecondary hover:text-accentCyan transition-colors shrink-0"
          >
            {copied ? <Check size={12} className="text-emerald-400" /> : <Copy size={12} />}
          </button>
        </div>

        <div className="text-base font-semibold text-textPrimary leading-tight">{top.commonName}</div>
        <div className="text-[11px] text-textSecondary">Family: {top.family}</div>

        {/* Confidence bar */}
        <div className="mt-1">
          <div className="flex justify-between text-[10px] text-textSecondary mb-1">
            <span>Confidence</span>
            <span>{top.confidence}%</span>
          </div>
          <div className="h-1.5 bg-white/5 rounded-full overflow-hidden">
            <div
              className={`h-full ${confidenceColor(top.confidence)} rounded-full
                          transition-all duration-700 ease-out`}
              style={{ width: `${top.confidence}%` }}
            />
          </div>
        </div>

        {/* Habitat tags */}
        <div className="flex flex-wrap gap-1.5 mt-1">
          {top.tags.map(tag => (
            <span
              key={tag}
              className="bg-emerald-500/10 text-emerald-400 border border-emerald-500/20
                         text-[10px] font-medium px-2 py-0.5 rounded"
            >
              {tag}
            </span>
          ))}
        </div>

        {/* Alt-predictions expander */}
        {species.length > 1 && (
          <div className="mt-auto pt-2 border-t border-white/5">
            <button
              onClick={(e) => { e.stopPropagation(); setExpanded(v => !v); }}
              className="flex items-center gap-1.5 text-[11px] text-textSecondary
                         hover:text-textPrimary transition-colors w-full"
            >
              {expanded ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
              {expanded ? 'Hide' : 'Show'} {species.length - 1} alternative{species.length > 2 ? 's' : ''}
            </button>

            {expanded && (
              <div className="mt-2 space-y-1.5">
                {species.slice(1).map(alt => (
                  <div
                    key={alt.rank}
                    className="flex items-center justify-between text-[11px] text-textSecondary"
                  >
                    <span className="truncate mr-2">{alt.commonName}</span>
                    <span className="shrink-0 text-textSecondary/60">{alt.confidence}%</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

/* ── SpeciesGrid ─────────────────────────────────────────────────────────── */
/**
 * Props:
 *   results: prediction object from backend (or null)
 *   isAnalyzing: boolean — show skeleton cards
 *   uploadedImageUrl: string | null — object URL of uploaded image
 *   searchQuery: string — filter text (empty = no filter)
 */
export default function SpeciesGrid({
  results = null,
  isAnalyzing = false,
  uploadedImageUrl = null,
  searchQuery = '',
  onCardClick,           // (prediction, imageUrl) => void
}) {
  /* ── Loading state ── */
  if (isAnalyzing) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {[1, 2, 3, 4].map(i => <SkeletonCard key={i} />)}
      </div>
    );
  }

  /* ── No results yet — show empty placeholders ── */
  if (!results) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {[1, 2, 3, 4, 5, 6, 7, 8].map(i => <EmptySlot key={i} index={i} />)}
      </div>
    );
  }

  /* ── Display top prediction as primary card, rest of predictions inside it ─ */
  const { predictions, processingTimeMs } = results;

  // If searchQuery is active, filter predictions client-side
  const filtered = searchQuery
    ? predictions.filter(p =>
        p.scientificName.toLowerCase().includes(searchQuery.toLowerCase()) ||
        p.commonName.toLowerCase().includes(searchQuery.toLowerCase()) ||
        p.family.toLowerCase().includes(searchQuery.toLowerCase())
      )
    : predictions;

  const emptySlotCount = Math.max(0, 4 - 1); // keep grid at least 4 wide

  return (
    <div className="flex flex-col gap-4">
      {/* Processing time banner */}
      <div className="text-[11px] text-textSecondary text-right pr-1">
        Analysis completed in <span className="text-accentCyan">{processingTimeMs} ms</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {/* Primary result card (all predictions inside) */}
        <ResultCard species={predictions} imageUrl={uploadedImageUrl} onCardClick={onCardClick} />

        {/* Fill remaining cells with filtered alternatives as individual cards */}
        {filtered.slice(1).map(pred => (
          <ResultCard key={pred.rank} species={[pred]} imageUrl={null} onCardClick={onCardClick} />
        ))}

        {/* Empty filler slots */}
        {Array.from({ length: Math.max(0, emptySlotCount - filtered.slice(1).length) }).map((_, i) => (
          <EmptySlot key={`empty-${i}`} index={filtered.length + i + 1} />
        ))}
      </div>
    </div>
  );
}
