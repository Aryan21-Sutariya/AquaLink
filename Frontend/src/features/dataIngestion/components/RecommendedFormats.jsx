import React from 'react';
import { FileSpreadsheet, FileCode, Dna } from 'lucide-react';

export default function RecommendedFormats() {
  const formats = [
    { name: 'CSV / Excel', desc: 'Tabular oceanographic data', icon: FileSpreadsheet, iconColor: 'text-emerald-400' },
    { name: 'XML / JSON', desc: 'Structured metadata', icon: FileCode, iconColor: 'text-blue-400' },
    { name: 'FASTQ', desc: 'Sequence data files', icon: Dna, iconColor: 'text-purple-400' },
  ];

  return (
    <div className="glass-panel p-6 rounded-2xl">
      <h3 className="text-accentCyan font-medium mb-6">Recommended Data Formats</h3>
      <div className="flex flex-col gap-4">
        {formats.map((format, idx) => {
          const Icon = format.icon;
          return (
            <div key={idx} className="bg-[#06142B]/50 border border-white/5 rounded-xl p-4 flex gap-4 items-center hover:bg-white/5 transition-colors cursor-pointer">
              <div className="p-2 bg-[#0A1F3D] rounded-lg border border-white/5">
                <Icon size={20} className={format.iconColor} />
              </div>
              <div>
                <p className="text-textPrimary text-sm font-medium mb-1">{format.name}</p>
                <p className="text-xs text-textSecondary">{format.desc}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
