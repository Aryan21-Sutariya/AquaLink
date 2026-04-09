import React, { useRef, useState } from 'react';
import { Search, Upload, X, ImageIcon } from 'lucide-react';

/**
 * SearchBar — handles both text search and image upload.
 * Props:
 *   onImageUpload(file: File)  — called when the user picks an image
 *   onSearch(query: string)    — called when text search is submitted
 *   isAnalyzing: boolean       — disables inputs while backend is busy
 *   previewUrl: string | null  — data-URL / object-URL of chosen image
 *   onClearImage()             — called when user removes the chosen image
 */
export default function SearchBar({
  onImageUpload,
  onSearch,
  isAnalyzing = false,
  previewUrl = null,
  onClearImage,
}) {
  const [query, setQuery] = useState('');
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file && onImageUpload) onImageUpload(file);
    // Reset so the same file can be re-selected
    e.target.value = '';
  };

  const handleSearch = (e) => {
    e.preventDefault();
    if (query.trim() && onSearch) onSearch(query.trim());
  };

  return (
    <div className="flex flex-col gap-3 bg-[#0A1224]/50 border border-white/5 rounded-2xl p-4 shadow-lg">
      {/* Image preview strip — shown after an image is chosen */}
      {previewUrl && (
        <div className="flex items-center gap-3 bg-[#0F1A30] border border-accentCyan/20 rounded-xl px-3 py-2">
          <img
            src={previewUrl}
            alt="Selected"
            className="h-10 w-10 rounded-lg object-cover border border-white/10 shrink-0"
          />
          <span className="text-xs text-textSecondary flex-1 truncate">
            {isAnalyzing ? (
              <span className="text-accentCyan animate-pulse">Analyzing image…</span>
            ) : (
              'Image selected — analysis complete'
            )}
          </span>
          <button
            onClick={onClearImage}
            className="text-textSecondary hover:text-white/80 transition-colors"
            title="Remove image"
          >
            <X size={15} />
          </button>
        </div>
      )}

      {/* Search row */}
      <form onSubmit={handleSearch} className="flex flex-col md:flex-row items-center gap-3">
        {/* Text input */}
        <div className="relative flex-1 w-full">
          <div className="absolute inset-y-0 left-4 flex items-center pointer-events-none">
            <Search size={16} className="text-textSecondary" />
          </div>
          <input
            id="species-search-input"
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search by species name or family…"
            disabled={isAnalyzing}
            className="w-full bg-[#0F1A30] border border-white/10 rounded-xl py-3 pl-10 pr-4 text-sm
                       text-textPrimary placeholder:text-textSecondary/70
                       focus:outline-none focus:border-accentCyan/50 focus:ring-1 focus:ring-accentCyan/50
                       disabled:opacity-50 transition-all"
          />
        </div>

        {/* Upload button */}
        <button
          type="button"
          id="species-upload-btn"
          disabled={isAnalyzing}
          onClick={() => fileInputRef.current?.click()}
          className="w-full md:w-auto px-5 py-3 flex items-center justify-center gap-2
                     bg-panel border-2 border-accentTeal/30 text-accentTeal rounded-xl text-sm font-medium
                     hover:bg-accentTeal/10 hover:border-accentTeal/60
                     disabled:opacity-50 disabled:cursor-not-allowed
                     transition-all whitespace-nowrap shadow-[0_0_15px_rgba(0,209,178,0.1)]"
        >
          {isAnalyzing ? (
            <>
              <div className="w-4 h-4 border-2 border-accentTeal/30 border-t-accentTeal rounded-full animate-spin" />
              Analyzing…
            </>
          ) : (
            <>
              <Upload size={15} />
              Upload Image
            </>
          )}
        </button>

        {/* Hidden real file input */}
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={handleFileChange}
        />
      </form>

      {/* Hint */}
      {!previewUrl && (
        <div className="flex items-center gap-2 text-[11px] text-textSecondary/60 px-1">
          <ImageIcon size={11} />
          <span>Accepts JPEG, PNG, WEBP up to 10 MB — model identifies 46 marine species</span>
        </div>
      )}
    </div>
  );
}
