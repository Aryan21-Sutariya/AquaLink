import React from 'react';
import { FileText, Table, FileSpreadsheet, Braces, Download } from 'lucide-react';

const formats = [
  { label: 'PDF Document', icon: FileText, color: 'text-rose-400' },
  { label: 'Excel Spreadsheet', icon: Table, color: 'text-emerald-400' },
  { label: 'CSV Data', icon: FileSpreadsheet, color: 'text-blue-400' },
  { label: 'JSON Format', icon: Braces, color: 'text-blue-400' }
];

export default function ExportFormats() {
  return (
    <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg">
      <h3 className="text-[15px] font-medium text-accentTeal mb-5">Export Formats</h3>
      
      <div className="flex flex-col gap-3">
        {formats.map((format, idx) => {
          const Icon = format.icon;
          return (
            <button key={idx} className="flex items-center justify-between w-full p-3.5 bg-[#060D1A]/50 border border-white/5 rounded-xl hover:bg-white/5 hover:border-white/10 transition-colors group">
              <div className="flex items-center gap-3">
                <div className={`p-1.5 rounded-md bg-white/5 ${format.color}`}>
                  <Icon size={16} />
                </div>
                <span className="text-[13px] font-medium text-textPrimary">{format.label}</span>
              </div>
              <Download size={14} className="text-textSecondary group-hover:text-textPrimary transition-colors" />
            </button>
          )
        })}
      </div>
    </div>
  );
}
