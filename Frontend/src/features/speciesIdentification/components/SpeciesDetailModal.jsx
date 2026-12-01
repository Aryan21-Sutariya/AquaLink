import React, { useEffect, useState, useCallback } from 'react';
import {
  X, MapPin, Thermometer, Ruler, Shield, UtensilsCrossed,
  Waves, Lightbulb, Loader2, AlertCircle, Copy, Check,
} from 'lucide-react';
import { API_BASE_URL, authFetch } from '../../../config/api';

const API_BASE = API_BASE_URL;

// ── IUCN status config ────────────────────────────────────────────────────────
const IUCN_CONFIG = {
  LC: { label: 'Least Concern',        color: 'bg-emerald-500',  text: 'text-emerald-400',  ring: 'ring-emerald-500/30' },
  NT: { label: 'Near Threatened',      color: 'bg-lime-500',     text: 'text-lime-400',    ring: 'ring-lime-500/30'    },
  VU: { label: 'Vulnerable',           color: 'bg-yellow-500',   text: 'text-yellow-400',  ring: 'ring-yellow-500/30'  },
  EN: { label: 'Endangered',           color: 'bg-orange-500',   text: 'text-orange-400',  ring: 'ring-orange-500/30'  },
  CR: { label: 'Critically Endangered',color: 'bg-red-500',      text: 'text-red-400',     ring: 'ring-red-500/30'     },
  DD: { label: 'Data Deficient',       color: 'bg-slate-500',    text: 'text-slate-400',   ring: 'ring-slate-500/30'   },
};

function iucn(code) {
  return IUCN_CONFIG[code] ?? IUCN_CONFIG.DD;
}

// ── Confidence badge ──────────────────────────────────────────────────────────
function confidenceColor(c) {
  if (c >= 85) return 'bg-emerald-500';
  if (c >= 60) return 'bg-yellow-500';
  return 'bg-red-400';
}

// ── Skeleton loader ───────────────────────────────────────────────────────────
function Skeleton({ className }) {
  return <div className={`bg-white/10 rounded animate-pulse ${className}`} />;
}

function ProfileSkeleton() {
  return (
    <div className="flex flex-col gap-5 animate-pulse">
      <Skeleton className="h-4 w-3/4" />
      <Skeleton className="h-3 w-full" />
      <Skeleton className="h-3 w-5/6" />
      <div className="grid grid-cols-2 gap-3">
        {[...Array(4)].map((_, i) => <Skeleton key={i} className="h-14 rounded-xl" />)}
      </div>
      <Skeleton className="h-3 w-full" />
      <Skeleton className="h-3 w-3/4" />
    </div>
  );
}

// ── Info tile ─────────────────────────────────────────────────────────────────
function InfoTile({ icon: Icon, label, value, accent = 'text-accentCyan' }) {
  return (
    <div className="bg-white/5 border border-white/8 rounded-xl p-3 flex flex-col gap-1.5">
      <div className={`flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-widest ${accent}`}>
        <Icon size={11} />
        {label}
      </div>
      <div className="text-sm text-textPrimary font-medium leading-snug">
        {value || '—'}
      </div>
    </div>
  );
}

// ── Main Modal ────────────────────────────────────────────────────────────────
/**
 * SpeciesDetailModal
 * Props:
 *   species      — prediction object: { classLabel, scientificName, commonName, family, confidence, tags }
 *   imageUrl     — object URL of uploaded image (or null)
 *   onClose()    — called when modal should close
 */
export default function SpeciesDetailModal({ species, imageUrl, onClose }) {
  const [profile, setProfile]   = useState(null);   // Groq profile data
  const [loading, setLoading]   = useState(true);
  const [error,   setError]     = useState(null);
  const [copied,  setCopied]    = useState(false);

  // Close on Escape key
  useEffect(() => {
    const handler = (e) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', handler);
    return () => document.removeEventListener('keydown', handler);
  }, [onClose]);

  // Prevent body scroll while modal is open
  useEffect(() => {
    document.body.style.overflow = 'hidden';
    return () => { document.body.style.overflow = ''; };
  }, []);

  // Fetch species profile from Groq via backend
  useEffect(() => {
    if (!species) return;
    let cancelled = false;

    const fetch_profile = async () => {
      setLoading(true);
      setError(null);
      try {
        const params = new URLSearchParams({
          name:       species.species_id,
          scientific: species.species_id,
          common:     species.species_name,
          family:     'Unknown',
        });
        const res = await authFetch(`${API_BASE}/species/info?${params}`);
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          throw new Error(err.detail || `Server error ${res.status}`);
        }
        const data = await res.json();
        if (!cancelled) setProfile(data.profile);
      } catch (e) {
        if (!cancelled) setError(e.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    fetch_profile();
    return () => { cancelled = true; };
  }, [species]);

  const copyName = useCallback(() => {
    navigator.clipboard.writeText(species.species_id);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }, [species.species_id]);

  const iucnCfg = iucn(profile?.iucn_code ?? 'DD');

  return (
    // Backdrop
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4
                 bg-black/70 backdrop-blur-sm
                 animate-in fade-in duration-200"
      onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}
    >
      {/* Modal panel */}
      <div
        className="relative w-full max-w-2xl max-h-[90vh] overflow-y-auto
                   bg-[#080F1E] border border-white/10 rounded-3xl shadow-2xl
                   shadow-black/60 ring-1 ring-white/5
                   animate-in zoom-in-95 slide-in-from-bottom-4 duration-300"
        style={{ scrollbarWidth: 'thin', scrollbarColor: 'rgba(255,255,255,0.1) transparent' }}
      >
        {/* ── Hero image strip ─────────────────────────────────────────── */}
        <div className="relative h-56 w-full overflow-hidden rounded-t-3xl bg-[#061021] shrink-0">
          {imageUrl ? (
            <img
              src={imageUrl}
              alt={species.species_name}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center">
              <Waves size={64} className="text-white/10" strokeWidth={0.8} />
            </div>
          )}

          {/* Gradient overlay */}
          <div className="absolute inset-0 bg-gradient-to-t from-[#080F1E] via-[#080F1E]/40 to-transparent" />

          {/* Close button */}
          <button
            onClick={onClose}
            className="absolute top-4 right-4 w-9 h-9 rounded-full bg-black/50
                       backdrop-blur-sm flex items-center justify-center
                       text-white/70 hover:text-white hover:bg-black/70
                       border border-white/10 transition-all z-10"
          >
            <X size={16} />
          </button>

          {/* Confidence chip */}
          <div className={`absolute top-4 left-4 ${confidenceColor(species.confidence)}
                           text-white text-[11px] font-bold px-3 py-1 rounded-full
                           shadow-lg backdrop-blur-sm`}>
            {species.confidence}% match
          </div>

          {/* Names overlay (bottom of hero) */}
          <div className="absolute bottom-0 left-0 right-0 px-6 pb-5">
            <div className="text-[12px] text-accentCyan font-medium italic mb-0.5">
              {species.species_id.replace(/_/g, ' ').toUpperCase()}
            </div>
            <div className="flex items-center gap-3">
              <h2 className="text-2xl font-bold text-white leading-tight">
                {species.species_name}
              </h2>
              <button
                onClick={copyName}
                title="Copy scientific name"
                className="text-white/40 hover:text-accentCyan transition-colors mt-0.5"
              >
                {copied ? <Check size={14} className="text-emerald-400" /> : <Copy size={14} />}
              </button>
            </div>
            <div className="text-[12px] text-white/50 mt-0.5">Species ID: {species.species_id}</div>
          </div>
        </div>

        {/* ── Body ────────────────────────────────────────────────────────── */}
        <div className="px-6 py-5 flex flex-col gap-5">

          {/* Tags row */}
          <div className="flex flex-wrap gap-2">
            {species.tags?.map(tag => (
              <span key={tag}
                className="bg-emerald-500/10 text-emerald-400 border border-emerald-500/20
                           text-[11px] font-medium px-2.5 py-1 rounded-full">
                {tag}
              </span>
            ))}
          </div>

          {/* Loading / Error / Profile */}
          {loading && <ProfileSkeleton />}

          {error && (
            <div className="flex items-start gap-3 bg-red-500/10 border border-red-500/30
                            text-red-400 rounded-xl px-4 py-3 text-sm">
              <AlertCircle size={16} className="shrink-0 mt-0.5" />
              <div>
                <div className="font-medium mb-1">Could not load species profile</div>
                <div className="text-red-400/70 text-xs">{error}</div>
                {error.includes('GROQ_API_KEY') && (
                  <div className="mt-2 text-xs text-red-300/60">
                    Add your Groq API key to <code className="bg-white/10 px-1 rounded">Backend/.env</code> and restart the server.
                  </div>
                )}
              </div>
            </div>
          )}

          {!loading && !error && profile && (
            <>
              {/* IUCN Status */}
              <div className={`flex items-center gap-3 rounded-xl px-4 py-3
                               bg-white/5 border border-white/8 ring-2 ${iucnCfg.ring}`}>
                <div className={`w-3 h-3 rounded-full ${iucnCfg.color} shrink-0`} />
                <div>
                  <div className={`text-xs font-semibold uppercase tracking-wider ${iucnCfg.text}`}>
                    IUCN Conservation Status
                  </div>
                  <div className="text-white font-medium text-sm mt-0.5">
                    {profile.iucn_status}
                  </div>
                </div>
                <div className={`ml-auto text-xs font-bold ${iucnCfg.text}
                                  border ${iucnCfg.ring.replace('ring-', 'border-').replace('/30', '/50')}
                                  px-2 py-0.5 rounded`}>
                  {profile.iucn_code}
                </div>
              </div>

              {/* Info tiles grid */}
              <div className="grid grid-cols-2 gap-3">
                <InfoTile
                  icon={Thermometer}
                  label="Temperature"
                  value={profile.temperature_range}
                  accent="text-orange-400"
                />
                <InfoTile
                  icon={Ruler}
                  label="Depth Range"
                  value={profile.depth_range}
                  accent="text-blue-400"
                />
                {profile.max_length_cm && (
                  <InfoTile
                    icon={Ruler}
                    label="Max Length"
                    value={`${profile.max_length_cm} cm`}
                    accent="text-purple-400"
                  />
                )}
                {profile.max_weight_kg && (
                  <InfoTile
                    icon={Shield}
                    label="Max Weight"
                    value={`${profile.max_weight_kg} kg`}
                    accent="text-pink-400"
                  />
                )}
              </div>

              {/* Regions */}
              {profile.regions?.length > 0 && (
                <div>
                  <div className="flex items-center gap-1.5 text-[10px] font-semibold
                                  uppercase tracking-widest text-accentCyan mb-2">
                    <MapPin size={11} />
                    Geographic Range
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {profile.regions.map(r => (
                      <span key={r}
                        className="bg-accentCyan/10 text-accentCyan border border-accentCyan/20
                                   text-[11px] font-medium px-2.5 py-1 rounded-full">
                        {r}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Description */}
              {profile.description && (
                <div>
                  <div className="text-[10px] font-semibold uppercase tracking-widest
                                  text-textSecondary mb-2">
                    Description
                  </div>
                  <p className="text-sm text-textPrimary/85 leading-relaxed">
                    {profile.description}
                  </p>
                </div>
              )}

              {/* Diet + Behavior row */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {profile.diet && (
                  <div className="bg-white/5 border border-white/8 rounded-xl p-3">
                    <div className="flex items-center gap-1.5 text-[10px] font-semibold
                                    uppercase tracking-widest text-yellow-400 mb-1.5">
                      <UtensilsCrossed size={11} />
                      Diet
                    </div>
                    <p className="text-xs text-textPrimary/80 leading-relaxed">{profile.diet}</p>
                  </div>
                )}
                {profile.behavior && (
                  <div className="bg-white/5 border border-white/8 rounded-xl p-3">
                    <div className="flex items-center gap-1.5 text-[10px] font-semibold
                                    uppercase tracking-widest text-violet-400 mb-1.5">
                      <Waves size={11} />
                      Behavior
                    </div>
                    <p className="text-xs text-textPrimary/80 leading-relaxed">{profile.behavior}</p>
                  </div>
                )}
              </div>

              {/* Interesting facts */}
              {profile.interesting_facts?.length > 0 && (
                <div>
                  <div className="flex items-center gap-1.5 text-[10px] font-semibold
                                  uppercase tracking-widest text-accentTeal mb-3">
                    <Lightbulb size={11} />
                    Interesting Facts
                  </div>
                  <ul className="flex flex-col gap-2.5">
                    {profile.interesting_facts.map((fact, i) => (
                      <li key={i}
                        className="flex items-start gap-3 text-sm text-textPrimary/80">
                        <span className="mt-0.5 w-5 h-5 rounded-full bg-accentTeal/15
                                         text-accentTeal text-[10px] font-bold
                                         flex items-center justify-center shrink-0">
                          {i + 1}
                        </span>
                        {fact}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          )}

          {/* Loading indicator at bottom while fetching */}
          {loading && (
            <div className="flex items-center justify-center gap-2 py-2 text-textSecondary text-xs">
              <Loader2 size={14} className="animate-spin text-accentCyan" />
              Generating species profile via AI…
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
