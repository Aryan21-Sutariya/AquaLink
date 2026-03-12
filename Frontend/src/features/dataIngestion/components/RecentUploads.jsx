import React from 'react';

export default function RecentUploads() {
  const uploads = [
    { name: 'ocean_temp_2024.csv', time: '2 hours ago' },
    { name: 'species_data.xlsx', time: '5 hours ago' },
    { name: 'station_metadata.xml', time: '1 day ago' },
  ];

  return (
    <div className="glass-panel p-6 rounded-2xl flex-1">
      <h3 className="text-accentCyan font-medium mb-6">Recent Uploads</h3>
      <div className="flex flex-col gap-3">
        {uploads.map((upload, idx) => (
          <div key={idx} className="bg-[#06142B]/50 border border-white/5 rounded-xl p-4 flex flex-col justify-center hover:bg-white/5 transition-colors cursor-pointer">
            <p className="text-textPrimary text-sm font-medium mb-1">{upload.name}</p>
            <p className="text-xs text-textSecondary">{upload.time}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
