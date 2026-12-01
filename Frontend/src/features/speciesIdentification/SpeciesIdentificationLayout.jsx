import React, { useState, useCallback } from 'react';
import Navbar from '../../components/Navbar';
import SearchBar from './components/SearchBar';
import AIStatusBar from './components/AIStatusBar';
import SpeciesGrid from './components/SpeciesGrid';
import SpeciesDatabase from './components/SpeciesDatabase';
import SpeciesDetailModal from './components/SpeciesDetailModal';
import { Sparkles, AlertCircle } from 'lucide-react';
import { API_BASE_URL, authFetch } from '../../config/api';

const API_BASE = API_BASE_URL;

/**
 * SpeciesIdentificationLayout
 * ──────────────────────────────────────────────────────────────────────────
 * State management hub for the Species Identification feature.
 * Owns the upload/analysis lifecycle and passes state down to child
 * components via props.
 */
export default function SpeciesIdentificationLayout({ onNavigate }) {
  const [activeTab,        setActiveTab]        = useState('Image Identification');
  const [isAnalyzing,      setIsAnalyzing]      = useState(false);
  const [results,          setResults]          = useState(null);
  const [uploadedImageUrl, setUploadedImageUrl] = useState(null); // object URL
  const [error,            setError]            = useState(null);
  const [searchQuery,      setSearchQuery]      = useState('');
  // Modal state
  const [modalSpecies,     setModalSpecies]     = useState(null); // prediction obj
  const [modalImageUrl,    setModalImageUrl]    = useState(null); // image for modal

  const tabs = ['Image Identification', 'Species Database'];

  // ── Handle image upload ───────────────────────────────────────────────
  const handleImageUpload = useCallback(async (file) => {
    // Revoke any previous object URL to free memory
    if (uploadedImageUrl) URL.revokeObjectURL(uploadedImageUrl);

    const objectUrl = URL.createObjectURL(file);
    setUploadedImageUrl(objectUrl);
    setResults(null);
    setError(null);
    setIsAnalyzing(true);

    try {
      const form = new FormData();
      form.append('file', file);

      const res = await authFetch(`${API_BASE}/api/species/identify`, {
        method: 'POST',
        body: form,
      });

      if (!res.ok) {
        const errJson = await res.json().catch(() => ({}));
        throw new Error(errJson.detail || `Server error ${res.status}`);
      }

      const data = await res.json();
      setResults(data);
    } catch (err) {
      console.error('Species analysis failed:', err);
      setError(err.message || 'Analysis failed. Is the backend running on port 8001?');
    } finally {
      setIsAnalyzing(false);
    }
  }, [uploadedImageUrl]);

  // ── Clear uploaded image ──────────────────────────────────────────────
  const handleClearImage = useCallback(() => {
    if (uploadedImageUrl) URL.revokeObjectURL(uploadedImageUrl);
    setUploadedImageUrl(null);
    setResults(null);
    setError(null);
    setSearchQuery('');
  }, [uploadedImageUrl]);

  // ── Text search (client-side filter of current results) ───────────────
  const handleSearch = useCallback((query) => {
    setSearchQuery(query);
  }, []);

  // ── Modal open/close ──────────────────────────────────────────────────
  const handleCardClick = useCallback((prediction, imgUrl) => {
    setModalSpecies(prediction);
    setModalImageUrl(imgUrl);
  }, []);

  const handleCloseModal = useCallback(() => {
    setModalSpecies(null);
    setModalImageUrl(null);
  }, []);

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative font-sans">
      <Navbar activePage="Species Identification" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10">

        {/* ── Header ── */}
        <div className="mb-6 flex items-start gap-3">
          <div className="mt-1">
            <Sparkles className="text-accentCyan" size={28} />
          </div>
          <div>
            <h2 className="text-[28px] font-semibold text-accentCyan mb-1 tracking-wide">
              Species Identification (AI)
            </h2>
            <p className="text-textSecondary text-sm">
              AI-powered marine species recognition — 46 classes, EfficientNet-B0 + CBAM
            </p>
          </div>
        </div>

        {/* ── Search / Upload Bar ── */}
        <div className="mb-6">
          <SearchBar
            onImageUpload={handleImageUpload}
            onSearch={handleSearch}
            isAnalyzing={isAnalyzing}
            previewUrl={uploadedImageUrl}
            onClearImage={handleClearImage}
          />
        </div>

        {/* ── Error Banner ── */}
        {error && (
          <div className="mb-6 flex items-center gap-3 bg-red-500/10 border border-red-500/30
                          text-red-400 rounded-xl px-4 py-3 text-sm animate-in fade-in duration-300">
            <AlertCircle size={16} className="shrink-0" />
            <span>{error}</span>
            <button
              onClick={() => setError(null)}
              className="ml-auto text-red-400/60 hover:text-red-400 transition-colors"
            >
              ✕
            </button>
          </div>
        )}

        {/* ── Tabs ── */}
        <div className="flex items-center gap-6 border-b border-white/10 mb-6">
          {tabs.map(tab => (
            <button
              key={tab}
              id={`tab-${tab.replace(/\s+/g, '-').toLowerCase()}`}
              onClick={() => setActiveTab(tab)}
              className={`pb-3 text-sm font-medium transition-all relative flex items-center gap-2 ${
                activeTab === tab ? 'text-accentCyan' : 'text-textSecondary hover:text-textPrimary'
              }`}
            >
              {tab === 'Image Identification' ? (
                <Sparkles size={14} className={activeTab === tab ? 'text-accentCyan' : 'text-textSecondary'} />
              ) : (
                <div className="w-3.5 h-3.5 rounded-sm border border-current opacity-70 flex items-center justify-center">
                  <div className="w-1.5 h-1.5 bg-current rounded-full" />
                </div>
              )}
              {tab}
              {activeTab === tab && (
                <div className="absolute bottom-[-1px] left-0 w-full h-[2px] bg-accentCyan" />
              )}
            </button>
          ))}
        </div>

        {/* ── Content ── */}
        {activeTab === 'Image Identification' && (
          <div className="animate-in fade-in duration-500 flex flex-col gap-6">
            <AIStatusBar />
            <SpeciesGrid
              results={results}
              isAnalyzing={isAnalyzing}
              uploadedImageUrl={uploadedImageUrl}
              searchQuery={searchQuery}
              onCardClick={handleCardClick}
            />
          </div>
        )}

        {activeTab === 'Species Database' && (
          <div className="animate-in fade-in zoom-in duration-500">
            <SpeciesDatabase />
          </div>
        )}

      </main>

      {/* ── Species Detail Modal (portal-level, outside <main>) ── */}
      {modalSpecies && (
        <SpeciesDetailModal
          species={modalSpecies}
          imageUrl={modalImageUrl}
          onClose={handleCloseModal}
        />
      )}
    </div>
  );
}
