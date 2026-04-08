import React from 'react';

const Loader = () => {
  return (
    <div className="flex flex-col gap-4 w-full">
      {[1, 2, 3].map((i) => (
        <div key={i} className="bg-[#0F2A4F] animate-pulse rounded-2xl p-6 w-full flex flex-col gap-3 border border-[#0A1F3D]">
          <div className="flex justify-between items-center">
            <div className="h-6 bg-[#06142B] rounded w-1/3"></div>
            <div className="h-6 bg-[#06142B] rounded w-16"></div>
          </div>
          <div className="h-4 bg-[#06142B] rounded w-full"></div>
          <div className="h-4 bg-[#06142B] rounded w-2/3"></div>
          <div className="flex justify-between items-center mt-2">
            <div className="h-4 bg-[#0A1F3D] rounded w-24"></div>
            <div className="h-8 bg-[#0A1F3D] rounded w-32"></div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default Loader;
