import React from 'react';
import Navbar from '../../components/Navbar';
import QuickActions from './components/QuickActions';
import StatCards from './components/StatCards';
import ReportConfiguration from './components/ReportConfiguration';
import TrendSnapshot from './components/TrendSnapshot';
import ExportFormats from './components/ExportFormats';
import RecentReports from './components/RecentReports';

export default function ReportsLayout({ onNavigate }) {
  return (
    <div className="bg-[#040D1D] min-h-screen text-textPrimary flex flex-col relative font-sans">
      <Navbar activePage="Reports" onNavigate={onNavigate} />

      <main className="flex-1 px-4 md:px-6 lg:px-8 py-8 w-full max-w-[1600px] mx-auto z-10 flex flex-col gap-6">
        
        {/* Header Section */}
        <div>
          <h2 className="text-[28px] font-semibold text-accentCyan mb-1 tracking-wide">
            Reports & Analytics
          </h2>
          <p className="text-textSecondary text-sm">
            Generate comprehensive marine data reports
          </p>
        </div>

        {/* Quick Actions Row */}
        <QuickActions />

        {/* Stat Cards Row */}
        <StatCards />

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 flex flex-col gap-6 animate-in fade-in duration-500 delay-100">
                <ReportConfiguration />
                <TrendSnapshot />
            </div>
            <div className="lg:col-span-1 flex flex-col gap-6 animate-in fade-in duration-500 delay-200">
                <ExportFormats />
                <RecentReports />
            </div>
        </div>

      </main>
    </div>
  );
}
