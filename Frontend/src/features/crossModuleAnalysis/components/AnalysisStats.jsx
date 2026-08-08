import React, { useMemo } from 'react';
import { Activity, GitMerge } from 'lucide-react';

function computePearson(data, k1, k2) {
  if (!data || data.length < 2) return null;
  const n = data.length;
  let sumX = 0, sumY = 0, sumXY = 0, sumX2 = 0, sumY2 = 0;

  for (let i = 0; i < n; i++) {
    const x = Number(data[i][k1]);
    const y = Number(data[i][k2]);
    if (isNaN(x) || isNaN(y)) return null; 
    sumX += x;
    sumY += y;
    sumXY += x * y;
    sumX2 += x * x;
    sumY2 += y * y;
  }

  const numerator = n * sumXY - sumX * sumY;
  const denominator = Math.sqrt((n * sumX2 - sumX * sumX) * (n * sumY2 - sumY * sumY));
  if (denominator === 0) return 0;
  return numerator / denominator;
}

export default function AnalysisStats({ data, parameterX, parameterY, loading, hasObservations }) {

  const stats = useMemo(() => {
    if (!hasObservations || loading || !data || data.length === 0) return null;
    
    const r = computePearson(data, parameterX, parameterY);
    if (r === null) return { r: 'N/A', relationship: 'Insufficient data', n: data.length };

    let strength = 'Weak';
    const absR = Math.abs(r);
    if (absR >= 0.7) strength = 'Strong';
    else if (absR >= 0.4) strength = 'Moderate';

    let direction = r > 0 ? 'Positive' : 'Negative';
    if (absR < 0.1) direction = 'Neutral';

    return { 
       r: r.toFixed(2), 
       relationship: `${strength} ${direction}`,
       n: data.length 
    };
  }, [data, parameterX, parameterY, loading, hasObservations]);

  if (!hasObservations) {
    return null;
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 relative z-10 w-full mb-2">
      
      <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-5 shadow-lg flex items-center justify-between">
         <div>
           <div className="text-xs text-textSecondary uppercase tracking-wider font-semibold mb-1">Data Points</div>
           <div className="text-2xl font-light text-white">
              {loading ? '-' : (stats ? stats.n : '0')}
           </div>
         </div>
         <div className="w-10 h-10 rounded-xl bg-blue-500/10 flex items-center justify-center border border-blue-500/20">
           <Activity size={20} className="text-blue-400" />
         </div>
      </div>

      <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-5 shadow-lg flex items-center justify-between">
         <div>
           <div className="text-xs text-textSecondary uppercase tracking-wider font-semibold mb-1">Correlation (r)</div>
           <div className="text-2xl font-light text-accentTeal">
              {loading ? '-' : (stats ? stats.r : 'N/A')}
           </div>
         </div>
         <div className="w-10 h-10 rounded-xl bg-emerald-500/10 flex items-center justify-center border border-emerald-500/20">
           <span className="text-emerald-400 font-bold text-lg font-serif italic">r</span>
         </div>
      </div>

      <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-5 shadow-lg flex items-center justify-between">
         <div>
           <div className="text-xs text-textSecondary uppercase tracking-wider font-semibold mb-1">Relationship</div>
           <div className="text-lg font-medium text-[#c084fc]">
              {loading ? '-' : (stats ? stats.relationship : 'Insufficient data')}
           </div>
         </div>
         <div className="w-10 h-10 rounded-xl bg-purple-500/10 flex items-center justify-center border border-purple-500/20">
           <GitMerge size={20} className="text-[#c084fc]" />
         </div>
      </div>

    </div>
  );
}
