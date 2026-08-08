import React from 'react';
import { FileText, Table, FileSpreadsheet, Braces, Download } from 'lucide-react';

export default function ExportFormats({ reportData, title }) {

  const triggerDownload = (content, mimeType, extension) => {
      const blob = new Blob([content], { type: mimeType });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `${title}_${new Date().getTime()}${extension}`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
  };

  const handleJSON = () => {
      if (!reportData) return;
      const jsonStr = JSON.stringify(reportData, null, 2);
      triggerDownload(jsonStr, 'application/json', '.json');
  };

  const handleCSV = () => {
      if (!reportData?.observations || reportData.observations.length === 0) return;
      const obs = reportData.observations;
      
      const keys = Object.keys(obs[0]);
      let csvStr = keys.join(',') + '\n';
      
      obs.forEach(row => {
          const line = keys.map(k => {
             const val = row[k];
             if (val === null || val === undefined) return '';
             // string escape logic basic fallback
             if (typeof val === 'string' && val.includes(',')) return `"${val}"`;
             return val;
          }).join(',');
          csvStr += line + '\n';
      });

      triggerDownload(csvStr, 'text/csv', '.csv');
  };

  const handlePDF = () => {
     // A simple native implementation leveraging Browser printing APIs gracefully bypassing heavy dependencies
     // Instructing browser to target the specific `report-preview-container` element mapping purely visually.
     window.print();
  };

  const formats = [
    { label: 'PDF Document', icon: FileText, color: 'text-rose-400', action: handlePDF },
    { label: 'CSV Data (Observations)', icon: FileSpreadsheet, color: 'text-emerald-400', action: handleCSV },
    { label: 'JSON Dataset', icon: Braces, color: 'text-blue-400', action: handleJSON }
  ];

  return (
    <div className="bg-[#0A1224] border border-white/5 rounded-2xl p-6 shadow-lg h-full print:hidden">
      <h3 className="text-[13px] font-semibold text-accentTeal mb-5 uppercase tracking-wider">Stateless Exports</h3>
      
      <div className="flex flex-col gap-3">
        {formats.map((format, idx) => {
          const Icon = format.icon;
          return (
            <button 
              key={idx} 
              onClick={format.action}
              className="flex items-center justify-between w-full p-3.5 bg-[#030914]/80 border border-white/5 rounded-xl hover:bg-white/10 hover:border-white/20 transition-all group cursor-pointer"
            >
              <div className="flex items-center gap-3">
                <div className={`p-1.5 rounded-md bg-white/5 ${format.color}`}>
                  <Icon size={16} />
                </div>
                <span className="text-[13px] font-medium text-textPrimary">{format.label}</span>
              </div>
              <Download size={14} className="text-textSecondary group-hover:text-accentCyan transition-colors" />
            </button>
          )
        })}
      </div>
      
      <div className="mt-4 pt-4 border-t border-white/5 flex justify-center text-center">
         <span className="text-[10px] text-textSecondary italic leading-tight">These functions export data natively out of local Browser RAM.</span>
      </div>
    </div>
  );
}
