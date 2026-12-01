import React, { useState } from 'react';
import SearchBar from '../components/SearchBar';
import ResultCard from '../components/ResultCard';
import Loader from '../components/Loader';
import { DatabaseZap } from 'lucide-react';
import Navbar from '../../../components/Navbar';
import { API_BASE_URL, authFetch } from '../../../config/api';

const DatasetSearch = ({ onNavigate }) => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) return;
    
    setIsLoading(true);
    setHasSearched(true);
    
    try {
      const response = await authFetch(`${API_BASE_URL}/search?query=${encodeURIComponent(query)}`);
      
      if (!response.ok) {
        throw new Error('Failed to fetch from backend');
      }
      
      const data = await response.json();
      setResults(data.results || []);
    } catch (error) {
      console.error("Dataset search error:", error);
      setResults([]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#06142B] text-[#E6F7FF] relative overflow-hidden font-sans flex flex-col">
      <Navbar activePage="Dataset Search" onNavigate={onNavigate} />
      
      {/* Background gradients */}
      <div className="fixed top-[-20%] left-[-10%] w-[50%] h-[50%] rounded-full bg-[#00E5FF]/5 blur-[120px] pointer-events-none" />
      <div className="fixed bottom-[-20%] right-[-10%] w-[50%] h-[50%] rounded-full bg-[#00D1B2]/5 blur-[120px] pointer-events-none" />

      {/* Main Content Area */}
      <div className="relative z-10 p-6 md:p-10 max-w-5xl mx-auto flex flex-col gap-10">
        
        {/* Header Section */}
        <div className="flex flex-col items-center text-center gap-4 mt-8">
          <div className="p-4 rounded-2xl bg-[#0A1F3D] border border-[#0F2A4F] shadow-[0_0_30px_rgba(0,229,255,0.05)] mb-2">
            <DatabaseZap className="h-10 w-10 text-[#00E5FF]" />
          </div>
          <h1 className="text-4xl md:text-5xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-[#E6F7FF] to-[#9CC7E6]">
            Dataset Search Engine
          </h1>
          <p className="text-lg text-[#9CC7E6] max-w-2xl">
            Discover marine datasets from global scientific sources to power your ocean analytics and models.
          </p>
        </div>

        {/* Search Section */}
        <SearchBar 
          query={query} 
          setQuery={setQuery} 
          onSearch={handleSearch} 
          isLoading={isLoading} 
        />

        {/* Results Section */}
        <div className="w-full max-w-3xl mx-auto flex flex-col gap-6 mt-4">
          {isLoading ? (
            <Loader />
          ) : hasSearched ? (
            results.length > 0 ? (
              <div className="flex flex-col gap-4 animate-in fade-in slide-in-from-bottom-4 duration-500">
                <div className="flex items-center justify-between mb-2">
                  <h3 className="text-xl font-semibold text-[#E6F7FF]">Top Results</h3>
                  <span className="text-sm text-[#9CC7E6] bg-[#0A1F3D] px-3 py-1 rounded-full border border-[#0F2A4F]">
                    {results.length} found
                  </span>
                </div>
                {results.map((result, idx) => (
                  <ResultCard key={result.link || idx} result={result} />
                ))}
              </div>
            ) : (
              <div className="bg-[#0A1F3D] border border-[#0F2A4F] rounded-2xl p-10 flex flex-col items-center justify-center text-center gap-4 animate-in fade-in">
                <div className="w-16 h-16 rounded-full bg-[#0F2A4F] flex items-center justify-center">
                  <DatabaseZap className="h-8 w-8 text-[#9CC7E6]/50" />
                </div>
                <h3 className="text-xl font-semibold text-[#E6F7FF]">No datasets found</h3>
                <p className="text-[#9CC7E6]">We couldn't find any marine datasets matching your query. Try a different search term or check our suggestions.</p>
              </div>
            )
          ) : null}
        </div>
      </div>
    </div>
  );
};

export default DatasetSearch;
