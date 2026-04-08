import React, { useState } from 'react';
import DashboardLayout from './features/dashboard/DashboardLayout';
import DataIngestionLayout from './features/dataIngestion/DataIngestionLayout';
import OceanographicLayout from './features/oceanographicAnalysis/OceanographicLayout';
import SpeciesIdentificationLayout from './features/speciesIdentification/SpeciesIdentificationLayout';
import SpatialMappingLayout from './features/spatialMapping/SpatialMappingLayout';
import CrossModuleLayout from './features/crossModuleAnalysis/CrossModuleLayout';
import ReportsLayout from './features/reports/ReportsLayout';
import DatasetSearch from './features/datasetSearch/pages/DatasetSearch';

function App() {
  const [activePage, setActivePage] = useState('Dataset Search'); // Set default to new page

  return (
    <div className="min-h-screen bg-[#040D1D] text-textPrimary font-sans">
      {activePage === 'Dashboard' && <DashboardLayout onNavigate={setActivePage} />}
      {activePage === 'Data Ingestion' && <DataIngestionLayout onNavigate={setActivePage} />}
      {activePage === 'Oceanographic' && <OceanographicLayout onNavigate={setActivePage} />}
      {activePage === 'Species Identification' && <SpeciesIdentificationLayout onNavigate={setActivePage} />}
      {activePage === 'Spatial Mapping & GIS' && <SpatialMappingLayout onNavigate={setActivePage} />}
      {activePage === 'Cross-Module Analysis' && <CrossModuleLayout onNavigate={setActivePage} />}
      {activePage === 'Reports' && <ReportsLayout onNavigate={setActivePage} />}
      {activePage === 'Dataset Search' && <DatasetSearch onNavigate={setActivePage} />}
      {activePage !== 'Dashboard' && activePage !== 'Data Ingestion' && activePage !== 'Oceanographic' && activePage !== 'Species Identification' && activePage !== 'Spatial Mapping & GIS' && activePage !== 'Cross-Module Analysis' && activePage !== 'Reports' && activePage !== 'Dataset Search' && (
        <div className="flex flex-col items-center justify-center min-h-screen animate-in fade-in">
            <h1 className="text-2xl text-accentCyan mb-4">Module '{activePage}' is under construction</h1>
            <button onClick={() => setActivePage('Dashboard')} className="px-4 py-2 bg-[#0A1F3D] hover:bg-white/5 border border-white/10 rounded-lg text-textPrimary transition-colors">
              Return to Dashboard
            </button>
        </div>
      )}
    </div>
  );
}

export default App;
