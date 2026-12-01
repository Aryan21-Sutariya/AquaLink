import React, { useState, useRef } from 'react';
import { Upload, Loader2 } from 'lucide-react';
import { API_BASE_URL, authFetch } from '../../../config/api';

const API_BASE = API_BASE_URL;

export default function FileUploadArea({ onUploadStart, onUploadSuccess, onUploadError, isUploading }) {
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setIsDragging(true);
    } else if (e.type === 'dragleave') {
      setIsDragging(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUpload(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleUpload(e.target.files[0]);
    }
  };

  const handleUpload = async (file) => {
    if (isUploading) return;
    onUploadStart();
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await authFetch(`${API_BASE}/datasets/upload`, {
        method: 'POST',
        body: formData,
      });
      const text = await res.text();
      let data;
      try {
        data = JSON.parse(text);
      } catch (e) {
        throw new Error(`Failed to parse backend response. Status: ${res.status}`);
      }
      if (!res.ok) {
        const errorDetail = data.detail || data;
        onUploadError(errorDetail);
        return;
      }
      onUploadSuccess(data);
    } catch (err) {
      onUploadError({ message: err.message || 'Network/backend error occurred.' });
    }
  };

  const handleClick = () => {
    if (!isUploading && fileInputRef.current) {
      fileInputRef.current.click();
    }
  };

  return (
    <div 
      className={`glass-panel p-10 rounded-2xl flex flex-col items-center justify-center border-dashed border-2 transition-colors relative ${isDragging ? 'border-accentCyan bg-accentCyan/5' : 'border-white/10 hover:border-accentCyan/30'} ${isUploading ? 'opacity-50 pointer-events-none' : ''}`}
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
      onClick={handleClick}
    >
      <input 
        type="file" 
        ref={fileInputRef} 
        onChange={handleChange}
        className="hidden" 
        accept=".csv,.xlsx,.xls"
      />
      <div className="w-16 h-16 rounded-full bg-cyan-500/10 flex items-center justify-center mb-6 border border-accentCyan/20">
        {isUploading ? (
          <Loader2 className="text-accentCyan animate-spin" size={28} />
        ) : (
          <Upload className="text-accentCyan" size={28} />
        )}
      </div>
      <p className="text-lg font-medium text-accentCyan mb-1">
        {isUploading ? 'Uploading & Processing...' : 'Drag & Drop Files'}
      </p>
      <p className="text-textSecondary mb-6">
        {isUploading ? 'Please wait while pipeline executes' : 'or click to browse'}
      </p>
      <p className="text-xs text-textSecondary mb-6">Supported formats: CSV, Excel</p>
      <button 
        type="button"
        disabled={isUploading}
        className="px-6 py-2.5 rounded-lg border border-accentCyan/50 text-accentCyan hover:bg-accentCyan/10 transition-colors font-medium disabled:opacity-50"
      >
        Browse Files
      </button>
    </div>
  );
}
