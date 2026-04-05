import React, { useState } from 'react';
import Navbar from '../../components/Navbar';
import SearchBar from './components/SearchBar';
import AIStatusBar from './components/AIStatusBar';
import SpeciesGrid from './components/SpeciesGrid';
import { Sparkles } from 'lucide-react';

export default function SpeciesIdentificationLayout({ onNavigate }) {
  const [activeTab, setActiveTab] = useState('Image Identification');
  const tabs = ['Image Identification', 'Species Database'];

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative font-sans">
      <Navbar activePage="Species Identification" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10">
        
        {/* Header Section */}
        <div className="mb-6 flex items-start gap-3">
          <div className="mt-1">
            <Sparkles className="text-accentCyan" size={28} />
          </div>
          <div>
            <h2 className="text-[28px] font-semibold text-accentCyan mb-1 tracking-wide">
              Species Identification (AI)
            </h2>
            <p className="text-textSecondary text-sm">
              AI-powered marine species recognition and database
            </p>
          </div>
        </div>

        {/* Search & Upload Bar */}
        <div className="mb-8">
          <SearchBar />
        </div>

        {/* Tabs */}
        <div className="flex items-center gap-6 border-b border-white/10 mb-6">
          {tabs.map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`pb-3 text-sm font-medium transition-all relative flex items-center gap-2 ${
                activeTab === tab ? 'text-accentCyan' : 'text-textSecondary hover:text-textPrimary'
              }`}
            >
              {tab === 'Image Identification' ? (
                <Sparkles size={14} className={activeTab === tab ? 'text-accentCyan' : 'text-textSecondary'} />
              ) : (
                <div className="w-3.5 h-3.5 rounded-sm border border-current opacity-70 flex items-center justify-center">
                   <div className="w-1.5 h-1.5 bg-current rounded-full"></div>
                </div>
              )}
              {tab}
              {activeTab === tab && (
                <div className="absolute bottom-[-1px] left-0 w-full h-[2px] bg-accentCyan" />
              )}
            </button>
          ))}
        </div>

        {/* Content Section */}
        {activeTab === 'Image Identification' && (
          <div className="animate-in fade-in duration-500 flex flex-col gap-6">
            <AIStatusBar />
            <SpeciesGrid />
          </div>
        )}

        {activeTab === 'Species Database' && (
           <div className="h-64 flex items-center justify-center bg-panel/30 border border-white/5 rounded-2xl animate-in fade-in zoom-in duration-500">
             <span className="text-textSecondary flex items-center gap-2">Database view loading...</span>
           </div>
        )}
      </main>
    </div>
  );
}
