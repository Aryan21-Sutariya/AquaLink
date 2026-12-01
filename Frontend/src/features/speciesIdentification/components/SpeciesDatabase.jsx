import React, { useEffect, useState } from 'react';
import { Database, Loader2, AlertCircle, Search } from 'lucide-react';
import { API_BASE_URL } from '../../../config/api';

const API_BASE = API_BASE_URL;

/**
 * SpeciesDatabase — Species Database tab content.
 * Fetches the full 46-class list from GET /classes and renders a
 * searchable, filterable table.
 *
 * Database integration note:
 * ─────────────────────────
 * When MongoDB / PostgreSQL is connected, replace the /classes fetch
 * with GET /api/species/database?page=N&limit=20 which should return
 * richer records including occurrence counts, last-seen timestamps, etc.
 */

// Static metadata mirroring model_loader.py SPECIES_META
const META = {
  Abudefduf_vaigiensis:          { common: 'Sergeant Major',           family: 'Pomacentridae',  habitat: 'Coral Reefs' },
  Aplocheilus_lineatus:           { common: 'Striped Panchax',          family: 'Aplocheilidae',  habitat: 'Freshwater' },
  Boleophthalmus_boddarti:        { common: "Boddart's Goggle-eyed Goby",family: 'Gobiidae',      habitat: 'Mudflats' },
  Caranx_ignobilis:               { common: 'Giant Trevally',           family: 'Carangidae',     habitat: 'Coastal' },
  Chaetodon_collare:              { common: 'Pakistani Butterflyfish',  family: 'Chaetodontidae', habitat: 'Coral Reefs' },
  Channa_punctata:                { common: 'Spotted Snakehead',        family: 'Channidae',      habitat: 'Freshwater' },
  Coryphaena_hippurus:            { common: 'Mahi-mahi',                family: 'Coryphaenidae',  habitat: 'Open Ocean' },
  Cyprinus_carpio:                { common: 'Common Carp',              family: 'Cyprinidae',     habitat: 'Freshwater' },
  Dawkinsia_filamentosa:          { common: 'Filament Barb',            family: 'Cyprinidae',     habitat: 'Freshwater' },
  Diodon_hystrix:                 { common: 'Spot-fin Porcupinefish',   family: 'Diodontidae',    habitat: 'Coral Reefs' },
  Etheostoma_caeruleum:           { common: 'Rainbow Darter',           family: 'Percidae',       habitat: 'Freshwater' },
  Glossogobius_giuris:            { common: 'Tank Goby',                family: 'Gobiidae',       habitat: 'Estuarine' },
  Haludaria_fasciata:             { common: 'Melon Barb',               family: 'Cyprinidae',     habitat: 'Freshwater' },
  Istiblennius_dussumieri:        { common: "Dussumier's Blenny",       family: 'Blenniidae',     habitat: 'Intertidal' },
  Istiophorus_platypterus:        { common: 'Indo-Pacific Sailfish',    family: 'Istiophoridae',  habitat: 'Open Ocean' },
  Lates_calcarifer:               { common: 'Barramundi',               family: 'Latidae',        habitat: 'Estuarine' },
  Mola_mola:                      { common: 'Ocean Sunfish',            family: 'Molidae',        habitat: 'Open Ocean' },
  Odonus_niger:                   { common: 'Redtooth Triggerfish',     family: 'Balistidae',     habitat: 'Coral Reefs' },
  Oncorhynchus_mykiss:            { common: 'Rainbow Trout',            family: 'Salmonidae',     habitat: 'Freshwater/Marine' },
  Oncorhynchus_nerka:             { common: 'Sockeye Salmon',           family: 'Salmonidae',     habitat: 'Marine' },
  Oncorhynchus_tshawytscha:       { common: 'Chinook Salmon',           family: 'Salmonidae',     habitat: 'Marine' },
  Phyllopteryx_taeniolatus:       { common: 'Weedy Sea Dragon',         family: 'Syngnathidae',   habitat: 'Temperate' },
  Pterois_miles:                  { common: 'Devil Firefish',           family: 'Scorpaenidae',   habitat: 'Coral Reefs' },
  Salvelinus_fontinalis:          { common: 'Brook Trout',              family: 'Salmonidae',     habitat: 'Freshwater' },
  Scatophagus_argus:              { common: 'Spotted Scat',             family: 'Scatophagidae',  habitat: 'Estuarine' },
  Xenentodon_cancila:             { common: 'Freshwater Garfish',       family: 'Belonidae',      habitat: 'Freshwater' },
  Xiphias_gladius:                { common: 'Swordfish',                family: 'Xiphiidae',      habitat: 'Open Ocean' },
  Zanclus_cornutus:               { common: 'Moorish Idol',             family: 'Zanclidae',      habitat: 'Coral Reefs' },
  amphiprion_ocellaris:           { common: 'Clownfish',                family: 'Pomacentridae',  habitat: 'Coral Reefs' },
  anabas_testudineus:             { common: 'Climbing Perch',           family: 'Anabantidae',    habitat: 'Freshwater' },
  aplocheilus_panchax:            { common: 'Blue Panchax',             family: 'Aplocheilidae',  habitat: 'Freshwater' },
  channa_striata:                 { common: 'Striped Snakehead',        family: 'Channidae',      habitat: 'Freshwater' },
  diodon_holocanthus:             { common: 'Long-spine Porcupinefish', family: 'Diodontidae',    habitat: 'Coral Reefs' },
  etroplus_suratensis:            { common: 'Green Chromide',           family: 'Cichlidae',      habitat: 'Estuarine' },
  gymnothorax_favagineus:         { common: 'Laced Moray',              family: 'Muraenidae',     habitat: 'Coral Reefs' },
  gymnothorax_pseudothyrsoideus:  { common: 'Highfin Moray',            family: 'Muraenidae',     habitat: 'Reef Ledges' },
  istigobius_ornatus:             { common: 'Ornate Goby',              family: 'Gobiidae',       habitat: 'Coastal' },
  lutjanus_argentimaculatus:      { common: 'Mangrove Red Snapper',     family: 'Lutjanidae',     habitat: 'Mangroves' },
  oncorhynchus_keta:              { common: 'Chum Salmon',              family: 'Salmonidae',     habitat: 'Marine' },
  oreochromis_mossambicus:        { common: 'Mozambique Tilapia',       family: 'Cichlidae',      habitat: 'Freshwater' },
  oreochromis_niloticus:          { common: 'Nile Tilapia',             family: 'Cichlidae',      habitat: 'Freshwater' },
  poecilia_reticulata:            { common: 'Guppy',                    family: 'Poeciliidae',    habitat: 'Freshwater' },
  pseudetroplus_maculatus:        { common: 'Orange Chromide',          family: 'Cichlidae',      habitat: 'Estuarine' },
  rachycentron_canadum:           { common: 'Cobia',                    family: 'Rachycentridae', habitat: 'Open Ocean' },
  terapon_jarbua:                 { common: 'Thornfish',                family: 'Terapontidae',   habitat: 'Estuarine' },
  wallago_attu:                   { common: 'Wallago Catfish',          family: 'Siluridae',      habitat: 'Freshwater' },
};

const HABITAT_COLORS = {
  'Coral Reefs':     'bg-cyan-500/10 text-cyan-400 border-cyan-500/20',
  'Freshwater':      'bg-blue-500/10 text-blue-400 border-blue-500/20',
  'Open Ocean':      'bg-indigo-500/10 text-indigo-400 border-indigo-500/20',
  'Estuarine':       'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
  'Mangroves':       'bg-green-500/10 text-green-400 border-green-500/20',
  'Marine':          'bg-violet-500/10 text-violet-400 border-violet-500/20',
  'Intertidal':      'bg-yellow-500/10 text-yellow-400 border-yellow-500/20',
  'Mudflats':        'bg-orange-500/10 text-orange-400 border-orange-500/20',
  'Coastal':         'bg-teal-500/10 text-teal-400 border-teal-500/20',
  'Temperate':       'bg-slate-500/10 text-slate-400 border-slate-500/20',
  'Reef Ledges':     'bg-pink-500/10 text-pink-400 border-pink-500/20',
  'Freshwater/Marine': 'bg-purple-500/10 text-purple-400 border-purple-500/20',
};

function habitatStyle(h) {
  return HABITAT_COLORS[h] ?? 'bg-white/5 text-textSecondary border-white/10';
}

export default function SpeciesDatabase() {
  const [classes, setClasses]   = useState([]);
  const [loading, setLoading]   = useState(true);
  const [fetchError, setFetchError] = useState(null);
  const [filter,  setFilter]    = useState('');

  useEffect(() => {
    let cancelled = false;
    const load = async () => {
      try {
        const res = await fetch(`${API_BASE}/classes`, { signal: AbortSignal.timeout(4000) });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        if (!cancelled) setClasses(data.classes || []);
      } catch {
        // Fallback: use keys from static META
        if (!cancelled) setClasses(Object.keys(META));
      } finally {
        if (!cancelled) setLoading(false);
      }
    };
    load();
    return () => { cancelled = true; };
  }, []);

  const filtered = classes.filter(c => {
    const m = META[c] ?? {};
    const q = filter.toLowerCase();
    return (
      c.toLowerCase().includes(q) ||
      (m.common ?? '').toLowerCase().includes(q) ||
      (m.family ?? '').toLowerCase().includes(q) ||
      (m.habitat ?? '').toLowerCase().includes(q)
    );
  });

  return (
    <div className="flex flex-col gap-4">
      {/* Header bar */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-sm text-textSecondary">
          <Database size={15} className="text-accentCyan" />
          <span>
            <span className="text-textPrimary font-medium">{filtered.length}</span>
            {' '}of {classes.length} species · trained model classes
          </span>
        </div>

        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-textSecondary pointer-events-none" />
          <input
            id="species-db-filter"
            type="text"
            value={filter}
            onChange={e => setFilter(e.target.value)}
            placeholder="Filter by name, family, habitat…"
            className="bg-[#0F1A30] border border-white/10 rounded-xl py-2 pl-8 pr-4 text-sm
                       text-textPrimary placeholder:text-textSecondary/60
                       focus:outline-none focus:border-accentCyan/50 transition-all w-64"
          />
        </div>
      </div>

      {/* Loading */}
      {loading && (
        <div className="flex items-center justify-center h-48 gap-3 text-textSecondary">
          <Loader2 size={20} className="animate-spin text-accentCyan" />
          <span>Loading species list…</span>
        </div>
      )}

      {/* Error */}
      {fetchError && (
        <div className="flex items-center gap-3 bg-red-500/10 border border-red-500/30 text-red-400 rounded-xl px-4 py-3 text-sm">
          <AlertCircle size={14} />
          {fetchError}
        </div>
      )}

      {/* Table */}
      {!loading && (
        <div className="bg-[#0A1224] border border-white/5 rounded-2xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-white/5 text-textSecondary text-left">
                  <th className="py-3 px-4 font-medium text-[11px] uppercase tracking-wider">#</th>
                  <th className="py-3 px-4 font-medium text-[11px] uppercase tracking-wider">Scientific Name</th>
                  <th className="py-3 px-4 font-medium text-[11px] uppercase tracking-wider">Common Name</th>
                  <th className="py-3 px-4 font-medium text-[11px] uppercase tracking-wider">Family</th>
                  <th className="py-3 px-4 font-medium text-[11px] uppercase tracking-wider">Primary Habitat</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((cls, i) => {
                  const m = META[cls] ?? {};
                  return (
                    <tr
                      key={cls}
                      className="border-b border-white/5 last:border-none
                                 hover:bg-white/5 transition-colors"
                    >
                      <td className="py-3 px-4 text-textSecondary text-[11px]">{i + 1}</td>
                      <td className="py-3 px-4 text-accentCyan font-medium italic text-[13px]">
                        {cls.replace(/_/g, ' ')}
                      </td>
                      <td className="py-3 px-4 text-textPrimary">{m.common ?? '—'}</td>
                      <td className="py-3 px-4 text-textSecondary">{m.family ?? '—'}</td>
                      <td className="py-3 px-4">
                        {m.habitat ? (
                          <span className={`text-[11px] font-medium px-2 py-0.5 rounded border ${habitatStyle(m.habitat)}`}>
                            {m.habitat}
                          </span>
                        ) : '—'}
                      </td>
                    </tr>
                  );
                })}

                {filtered.length === 0 && (
                  <tr>
                    <td colSpan={5} className="py-10 text-center text-textSecondary text-sm">
                      No species match "{filter}"
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* DB Integration hint */}
      <p className="text-[11px] text-textSecondary/50 text-right">
        💡 Connect to MongoDB/PostgreSQL to enrich with occurrence counts and sighting history.
      </p>
    </div>
  );
}
