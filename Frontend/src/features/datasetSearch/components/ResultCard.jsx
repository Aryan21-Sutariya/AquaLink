import React from 'react';
import { ExternalLink, Database, BookOpen, Code2 } from 'lucide-react';

const ResultCard = ({ result }) => {
  const getTagIcon = (tag) => {
    switch(tag?.toLowerCase()) {
      case 'api': return <Code2 className="w-3 h-3 mr-1" />;
      case 'research': return <BookOpen className="w-3 h-3 mr-1" />;
      default: return <Database className="w-3 h-3 mr-1" />;
    }
  };

  return (
    <div className="bg-[#0F2A4F] border border-[#0F2A4F] hover:border-[#00E5FF]/50 rounded-2xl p-6 transition-all duration-300 hover:scale-[1.01] hover:shadow-[0_0_20px_rgba(0,229,255,0.1)] group flex flex-col items-start gap-3 w-full">
      <div className="flex justify-between items-start w-full gap-4">
        <a 
          href={result.link} 
          target="_blank" 
          rel="noopener noreferrer"
          className="text-xl font-semibold text-[#E6F7FF] group-hover:text-[#00E5FF] transition-colors flex items-center gap-2"
        >
          {result.title}
        </a>
        <div className="flex items-center px-3 py-1 rounded-full bg-[#06142B] border border-[#00E5FF]/20 text-[#00E5FF] text-xs font-medium shrink-0 shadow-[0_0_10px_rgba(0,229,255,0.05)]">
          {getTagIcon(result.tag)}
          {result.tag || 'Dataset'}
        </div>
      </div>
      
      <p className="text-[#9CC7E6] leading-relaxed line-clamp-2">
        {result.snippet}
      </p>
      
      <div className="mt-2 flex flex-col sm:flex-row justify-between items-start sm:items-center w-full pt-4 border-t border-[#0A1F3D] gap-4">
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded bg-[#0A1F3D] flex items-center justify-center text-xs font-bold text-[#9CC7E6]">
            {result.source.charAt(0).toUpperCase()}
          </div>
          <span className="text-sm font-medium text-[#9CC7E6] hover:text-[#E6F7FF] transition-colors">{result.source}</span>
        </div>
        
        <a 
          href={result.link}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-2 px-5 py-2 bg-[#0A1F3D] hover:bg-[#00E5FF]/10 text-[#00E5FF] border border-[#00E5FF]/30 hover:border-[#00E5FF] rounded-lg transition-all text-sm font-medium"
        >
          Visit Dataset
          <ExternalLink className="w-4 h-4" />
        </a>
      </div>
    </div>
  );
};

export default ResultCard;
