import React from 'react';
import { Cpu } from 'lucide-react';

export default function AIStatusBar() {
  return (
    <div className="flex items-center gap-4 bg-[#0A1224] border border-white/5 rounded-xl p-3 shadow-sm">
      <div className="w-8 h-8 rounded bg-purple-500/20 flex items-center justify-center shrink-0">
        <Cpu size={16} className="text-purple-400" />
      </div>
      
      <div>
        <div className="text-sm text-textPrimary font-medium flex items-center gap-2">
          AI Model: MarineNet v3.2
        </div>
        <div className="text-xs text-textSecondary mt-0.5">
          Trained on 2.4M marine species images <span className="mx-1">•</span> 99.2% accuracy
        </div>
      </div>
    </div>
  );
}
