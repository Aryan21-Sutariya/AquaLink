import React from 'react';
import { Lightbulb, Info } from 'lucide-react';

export default function Recommendations({ result }) {
  if (!result || !result.recommendation_result || !result.recommendation_result.recommendations) return null;

  const recResult = result.recommendation_result;
  const metrics = recResult.recommendations;

  if (metrics.length === 0) return null;

  return (
    <div className="glass-panel p-6 rounded-2xl animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-accentCyan font-medium flex items-center gap-2">
          <Lightbulb size={18} className="text-accentCyan" />
          Researcher Recommendations
        </h3>
        {recResult.model_used && (
          <span className="text-xs text-emerald-400/80 bg-emerald-400/10 px-2 py-1 rounded">
            AI Generated ({recResult.model_used})
          </span>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {metrics.map((rec, idx) => (
          <div key={idx} className="p-5 rounded-xl bg-[#06142B]/60 border border-white/5 hover:border-accentCyan/20 transition-colors flex flex-col h-full">
            <div className="flex justify-between items-start mb-3">
              <h4 className="text-white font-medium text-sm leading-tight pr-4">{rec.title}</h4>
              <span className={`text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-sm ${
                rec.priority === 'high' ? 'bg-red-500/20 text-red-300' :
                rec.priority === 'medium' ? 'bg-yellow-500/20 text-yellow-300' :
                'bg-blue-500/20 text-blue-300'
              }`}>
                {rec.priority}
              </span>
            </div>
            
            <p className="text-sm text-textSecondary mb-4 flex-1">{rec.reason}</p>
            
            <div className="mt-auto space-y-3">
              <div className="bg-black/20 p-3 rounded-lg border border-white/5">
                <p className="text-xs text-textSecondary uppercase tracking-wider mb-1">Action</p>
                <p className="text-sm text-white/90">{rec.action}</p>
              </div>
              <div className="flex items-start gap-2 text-accentCyan/80 bg-accentCyan/5 p-3 rounded-lg border border-accentCyan/10">
                <Info size={14} className="mt-0.5 shrink-0" />
                <p className="text-xs">{rec.expected_benefit}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
