import React, { useState } from 'react';
import Navbar from '../../components/Navbar';
import DataConfiguration from './components/DataConfiguration';
import FileUploadArea from './components/FileUploadArea';
import PipelineStatus from './components/PipelineStatus';
import RecommendedFormats from './components/RecommendedFormats';

// New Result Components
import DatasetSummary from './components/DatasetSummary';
import ModuleCompatibility from './components/ModuleCompatibility';
import Recommendations from './components/Recommendations';
import Visualizations from './components/Visualizations';

export default function DataIngestionLayout({ onNavigate }) {
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);
  const [datasetResult, setDatasetResult] = useState(null);

  const handleUploadStart = () => {
    setIsUploading(true);
    setUploadError(null);
    setDatasetResult(null);
  };

  const handleUploadSuccess = (data) => {
    setIsUploading(false);
    setDatasetResult(data);
  };

  const handleUploadError = (errMessage) => {
    setIsUploading(false);
    setUploadError(errMessage);
  };

  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative overflow-hidden font-sans">
      {/* Background ambient light effects */}
      <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-accentCyan/5 rounded-full blur-[120px] pointer-events-none"></div>
      <div className="absolute bottom-1/4 right-0 w-[600px] h-[600px] bg-teal-500/5 rounded-full blur-[150px] pointer-events-none"></div>

      <div className="print:hidden">
        <Navbar activePage="Data Ingestion" onNavigate={onNavigate} />
      </div>

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10 animate-in fade-in slide-in-from-bottom-4 duration-500 ease-out">
        
        {/* Header Section */}
        <div className="mb-8 print:hidden">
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
            <div className="print:hidden">
              <DataConfiguration />
            </div>
            
            <div className="print:hidden">
              <FileUploadArea 
                isUploading={isUploading} 
                onUploadStart={handleUploadStart}
                onUploadSuccess={handleUploadSuccess}
                onUploadError={handleUploadError}
              />
            </div>
            
            {/* Always show Pipeline Status, it updates dynamically */}
            <div className="print:hidden">
              <PipelineStatus 
                isUploading={isUploading} 
                result={datasetResult} 
                error={uploadError} 
              />
            </div>
          </div>

          {/* Right Column (Side Panels) */}
          <div className="flex flex-col gap-6 print:hidden">
            <RecommendedFormats />
          </div>

        </div>

        {/* Full-width results section */}
        {datasetResult && datasetResult.status === 'completed' && (
          <div className="flex flex-col gap-6 mt-6">
            <DatasetSummary result={datasetResult} />
            <ModuleCompatibility result={datasetResult} />
            <Recommendations result={datasetResult} />
            <Visualizations result={datasetResult} />
          </div>
        )}

      </main>
    </div>
  );
}
