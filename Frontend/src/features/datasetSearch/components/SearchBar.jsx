import React from 'react';
import { Search } from 'lucide-react';

const SearchBar = ({ query, setQuery, onSearch, isLoading }) => {
  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      onSearch();
    }
  };

  return (
    <div className="w-full max-w-3xl mx-auto flex flex-col items-center gap-4">
      <div className="relative w-full group">
        <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
          <Search className="h-5 w-5 text-[#9CC7E6] group-focus-within:text-[#00E5FF] transition-colors" />
        </div>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Search marine datasets (e.g., fish dataset, SST Arabian Sea)"
          className="w-full bg-[#0A1F3D] text-[#E6F7FF] placeholder-[#9CC7E6] border border-[#0F2A4F] focus:border-[#00E5FF] focus:ring-1 focus:ring-[#00E5FF] focus:outline-none rounded-full py-4 pl-12 pr-32 shadow-[0_4px_20px_rgba(0,0,0,0.2)] focus:shadow-[0_0_20px_rgba(0,229,255,0.15)] transition-all text-lg"
        />
        <button
          onClick={onSearch}
          disabled={isLoading}
          className="absolute inset-y-2 right-2 px-6 bg-gradient-to-r from-[#00E5FF] to-[#00D1B2] text-[#06142B] font-semibold rounded-full hover:shadow-[0_0_15px_rgba(0,229,255,0.4)] transition-all disabled:opacity-70 disabled:cursor-not-allowed hover:scale-[1.02] active:scale-[0.98]"
        >
          {isLoading ? 'Searching...' : 'Search'}
        </button>
      </div>
      
      <div className="flex flex-wrap justify-center gap-3 text-sm mt-2">
        <span className="text-[#9CC7E6] flex items-center">Example suggestions:</span>
        <button onClick={() => { setQuery("Fish classification dataset"); setTimeout(onSearch, 100); }} className="text-[#00E5FF] hover:text-[#00D1B2] hover:underline transition-colors px-2 py-1 rounded bg-[#0A1F3D]/50 border border-[#0F2A4F] hover:border-[#00E5FF]/50">"Fish classification dataset"</button>
        <button onClick={() => { setQuery("Sea surface temperature India"); setTimeout(onSearch, 100); }} className="text-[#00E5FF] hover:text-[#00D1B2] hover:underline transition-colors px-2 py-1 rounded bg-[#0A1F3D]/50 border border-[#0F2A4F] hover:border-[#00E5FF]/50">"Sea surface temperature India"</button>
        <button onClick={() => { setQuery("Ocean salinity data"); setTimeout(onSearch, 100); }} className="text-[#00E5FF] hover:text-[#00D1B2] hover:underline transition-colors px-2 py-1 rounded bg-[#0A1F3D]/50 border border-[#0F2A4F] hover:border-[#00E5FF]/50">"Ocean salinity data"</button>
      </div>
    </div>
  );
};

export default SearchBar;
