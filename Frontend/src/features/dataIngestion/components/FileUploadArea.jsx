import React from 'react';
import { Upload } from 'lucide-react';

export default function FileUploadArea() {
  return (
    <div className="glass-panel p-10 rounded-2xl flex flex-col items-center justify-center border-dashed border-2 border-white/10 hover:border-accentCyan/30 transition-colors">
      <div className="w-16 h-16 rounded-full bg-cyan-500/10 flex items-center justify-center mb-6 border border-accentCyan/20">
        <Upload className="text-accentCyan" size={28} />
      </div>
      <p className="text-lg font-medium text-accentCyan mb-1">Drag & Drop Files</p>
      <p className="text-textSecondary mb-6">or click to browse</p>
      <p className="text-xs text-textSecondary mb-6">Supported formats: CSV, Excel, XML, FASTQ</p>
      <button className="px-6 py-2.5 rounded-lg border border-accentCyan/50 text-accentCyan hover:bg-accentCyan/10 transition-colors font-medium">
        Browse Files
      </button>
    </div>
  );
}
