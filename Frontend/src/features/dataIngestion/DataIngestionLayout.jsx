import React from 'react';
import Navbar from '../../components/Navbar';
import DataConfiguration from './components/DataConfiguration';
import FileUploadArea from './components/FileUploadArea';
import ValidationPipeline from './components/ValidationPipeline';
import RecommendedFormats from './components/RecommendedFormats';
import RecentUploads from './components/RecentUploads';

export default function DataIngestionLayout({ onNavigate }) {
  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative overflow-hidden font-sans">
      {/* Background ambient light effects */}
      <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-accentCyan/5 rounded-full blur-[120px] pointer-events-none"></div>
      <div className="absolute bottom-1/4 right-0 w-[600px] h-[600px] bg-teal-500/5 rounded-full blur-[150px] pointer-events-none"></div>

      <Navbar activePage="Data Ingestion" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10 animate-in fade-in slide-in-from-bottom-4 duration-500 ease-out">
        
        {/* Header Section */}
        <div className="mb-8">
          <h2 className="text-3xl font-light text-accentCyan mb-2 font-semibold tracking-wide shadow-accentCyan/20 drop-shadow-md">
            Data Ingestion
          </h2>
          <p className="text-textSecondary text-sm md:text-base">
            Upload and validate marine research data
          </p>
        </div>

        {/* Layout Grid */}
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
          
          {/* Left Column (Main Form & Upload) */}
          <div className="xl:col-span-2 flex flex-col gap-6">
            <DataConfiguration />
            <FileUploadArea />
            <ValidationPipeline />
          </div>

          {/* Right Column (Side Panels) */}
          <div className="flex flex-col gap-6">
            <RecommendedFormats />
            <RecentUploads />
          </div>

        </div>

      </main>
    </div>
  );
}
