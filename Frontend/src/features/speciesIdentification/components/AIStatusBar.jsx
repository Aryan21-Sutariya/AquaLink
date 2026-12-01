import React, { useEffect, useState } from 'react';
import { Cpu, Wifi, WifiOff, Loader2 } from 'lucide-react';
import { API_BASE_URL } from '../../../config/api';

const API_BASE = API_BASE_URL;

/**
 * AIStatusBar — fetches /health on mount to display real model metadata.
 * Falls back gracefully to a "Connecting…" state if the backend is offline.
 */
export default function AIStatusBar() {
  const [info, setInfo]     = useState(null);   // model health info
  const [status, setStatus] = useState('loading'); // 'loading' | 'online' | 'offline'

  useEffect(() => {
    let cancelled = false;

    const fetchHealth = async () => {
      try {
        const res = await fetch(`${API_BASE}/health`, { signal: AbortSignal.timeout(4000) });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        if (!cancelled) {
          setInfo(data);
          setStatus('online');
        }
      } catch {
        if (!cancelled) setStatus('offline');
      }
    };

    fetchHealth();
    return () => { cancelled = true; };
  }, []);

  const statusConfig = {
    loading: {
      dot: 'bg-yellow-400 animate-pulse',
      text: 'Connecting…',
      Icon: Loader2,
      iconClass: 'text-yellow-400 animate-spin',
    },
    online: {
      dot: 'bg-emerald-400',
      text: 'Online',
      Icon: Wifi,
      iconClass: 'text-emerald-400',
    },
    offline: {
      dot: 'bg-red-400 animate-pulse',
      text: 'Backend Offline — start uvicorn on port 8001',
      Icon: WifiOff,
      iconClass: 'text-red-400',
    },
  };

  const cfg = statusConfig[status];

  return (
    <div className="flex items-center gap-4 bg-[#0A1224] border border-white/5 rounded-xl p-3 shadow-sm">
      {/* Icon block */}
      <div className="w-9 h-9 rounded-lg bg-purple-500/20 flex items-center justify-center shrink-0">
        <Cpu size={17} className="text-purple-400" />
      </div>

      {/* Model info */}
      <div className="flex-1 min-w-0">
        <div className="text-sm text-textPrimary font-medium truncate">
          {info?.modelVersion ?? 'AquaLinkSpeciesCNN — EfficientNet-B0 + CBAM'}
        </div>
        <div className="text-xs text-textSecondary mt-0.5 flex flex-wrap gap-x-3 gap-y-0.5">
          {info ? (
            <>
              <span>{info.numClasses} species classes</span>
              <span>•</span>
              <span>Device: {info.device.toUpperCase()}</span>
            </>
          ) : (
            <span>Trained on 46 marine &amp; freshwater species</span>
          )}
        </div>
      </div>

      {/* Status badge */}
      <div className="flex items-center gap-2 shrink-0">
        <span className={`w-2 h-2 rounded-full ${cfg.dot}`} />
        <span className="text-[11px] text-textSecondary hidden sm:inline">{cfg.text}</span>
        <cfg.Icon size={14} className={cfg.iconClass} />
      </div>
    </div>
  );
}
