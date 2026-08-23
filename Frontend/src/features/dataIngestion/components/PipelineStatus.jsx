import React from 'react';
import { CheckCircle2, AlertTriangle, Circle, XCircle, Loader2 } from 'lucide-react';

export default function PipelineStatus({ isUploading, result, error }) {
  const isFailed = !!error;
  const isSuccess = result && result.status === 'completed';

  const determineStatus = (stageCompleted, stageFailed, isProcessing) => {
    if (stageFailed) return { label: 'Failed', icon: XCircle, color: 'text-red-400', pulse: false };
    if (stageCompleted) return { label: 'Completed', icon: CheckCircle2, color: 'text-emerald-400', pulse: false };
    if (isProcessing) return { label: 'Processing', icon: Loader2, color: 'text-accentCyan', pulse: true };
    return { label: 'Pending', icon: Circle, color: 'text-textSecondary/50', pulse: false };
  };

  // We logically flow through these statuses based on the response presence
  // Since the backend is synchronous, while uploading all are "Processing" or "Pending"
  // Once done, all success. If error, 'Failed' + rest 'Pending'.
  
  const steps = [
    { name: 'Validation', ...determineStatus(isSuccess, isFailed && (typeof error === 'object' ? error.stage === 'validation' || error.stage === 'upload' : error.toLowerCase().includes('valid')), isUploading) },
    { name: 'Compatibility (AI #1)', ...determineStatus(isSuccess, false, isUploading) },
    { name: 'Preprocessing', ...determineStatus(isSuccess, false, isUploading) },
    { name: 'Summary', ...determineStatus(isSuccess, false, isUploading) },
    { name: 'Module Detection', ...determineStatus(isSuccess, false, isUploading) },
    { name: 'Visualization', ...determineStatus(isSuccess, false, isUploading) },
    { name: 'Recommendations (AI #2)', ...determineStatus(isSuccess, false, isUploading) },
  ];

  return (
    <div className="glass-panel p-6 rounded-2xl">
      <h3 className="text-accentCyan font-medium mb-6">Pipeline Status</h3>
      
      {error && typeof error === 'object' && (
        <div className="mb-6 rounded-xl border border-red-500/20 bg-[#06142B]/80 text-red-50 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-1 h-full bg-red-500" />
          <div className="p-5">
            <h4 className="text-red-400 font-semibold mb-2 flex items-center gap-2">
              <XCircle size={18} /> PIPELINE FAILED
            </h4>
            <p className="text-sm mb-4 text-white/90">{error.message || 'The uploaded file could not be accepted.'}</p>
            
            <div className="bg-red-500/10 rounded-lg p-3 border border-red-500/10 mb-4">
              <p className="text-xs text-red-300 font-medium mb-1 uppercase tracking-wider">Reason</p>
              <p className="text-sm text-red-100">{error.details || error.message || 'Unknown error'}</p>
            </div>
            
            {(error.error_code === 'UPLOAD_VALIDATION_ERROR' || error.stage === 'upload' || error.stage === 'validation') && (
              <div className="mb-4">
                <p className="text-xs text-textSecondary uppercase tracking-wider mb-1">Supported formats</p>
                <p className="text-sm">CSV, XLS, XLSX</p>
              </div>
            )}
            <p className="text-sm text-textSecondary">Please upload a supported dataset and try again.</p>
          </div>
        </div>
      )}
      
      {error && typeof error === 'string' && (
        <div className="mb-6 p-4 rounded-xl border border-red-500/20 bg-red-500/10 text-red-400 text-sm">
          <p className="font-medium mb-1">Pipeline Failed</p>
          <p className="opacity-90">{error}</p>
        </div>
      )}

      <div className="flex flex-col gap-3">
        {steps.map((step, idx) => {
          const Icon = step.icon;
          return (
            <div key={idx} className={`flex items-center justify-between p-4 rounded-xl border border-white/5 bg-[#06142B]/50 transition-colors ${step.pulse ? 'border-accentCyan/30' : ''}`}>
              <div className="flex items-center gap-3">
                <Icon size={18} className={`${step.color} ${step.pulse ? 'animate-spin' : ''}`} />
                <span className="text-textPrimary text-sm">{step.name}</span>
              </div>
              <span className={`text-xs font-medium ${step.color}`}>{step.label}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
