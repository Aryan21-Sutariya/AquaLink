import React from 'react';
import { API_BASE_URL } from '../../../config/api';

const API_BASE = API_BASE_URL;

export default function DatasetSummary({ result }) {
  if (!result || !result.summary_result) return null;

  const summary = result.summary_result.dataset_overview;
  const preproc = result.preprocessing_result;
  const issues = result.summary_result.quality_issues || [];

  const filename = result.filename || 'dataset';
  const stem = filename.substring(0, filename.lastIndexOf('.')) || filename;
  const safeSlug = stem.replace(/[^A-Za-z0-9_-]+/g, '_').replace(/_+/g, '_').replace(/_$/, '').replace(/^_/, '') || 'dataset';
  const cleanDataUrl = `${API_BASE}/visualizations/${encodeURIComponent(safeSlug)}/clean_data.csv`;

  return (
    <div className="glass-panel p-6 rounded-2xl animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-6 gap-4">
        <h3 className="text-accentCyan font-medium">Dataset Summary & Cleaning</h3>
        <div className="flex gap-3 print:hidden shadow-xl drop-shadow-xl z-50">
          <a
            href={cleanDataUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="px-4 py-2 bg-[#06142B]/90 hover:bg-[#06142B] border border-white/10 rounded-lg text-sm text-textPrimary transition-colors flex items-center gap-2 cursor-pointer shadow-lg"
          >
            Download Clean Data
          </a>
          <button
            onClick={() => window.print()}
            className="px-4 py-2 bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/30 rounded-lg text-sm text-emerald-400 transition-colors flex items-center gap-2 shadow-lg"
          >
            Download Analysis PDF
          </button>
        </div>
      </div>
      
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div className="p-4 rounded-xl bg-[#06142B]/50 border border-white/5 text-center">
          <p className="text-textSecondary text-xs mb-1">Quality Score</p>
          <p className="text-2xl font-bold text-emerald-400">{summary.quality_score}%</p>
          <p className="text-[10px] text-emerald-500 tracking-wider uppercase mt-1">{summary.quality_level}</p>
        </div>
        
        <div className="p-4 rounded-xl bg-[#06142B]/50 border border-white/5 text-center">
          <p className="text-textSecondary text-xs mb-1">Rows Retained</p>
          <p className="text-xl font-semibold text-textPrimary">{preproc.rows_after}</p>
          <p className="text-xs text-textSecondary mt-1">from {preproc.rows_before}</p>
        </div>

        <div className="p-4 rounded-xl bg-[#06142B]/50 border border-white/5 text-center">
          <p className="text-textSecondary text-xs mb-1">Columns</p>
          <p className="text-xl font-semibold text-textPrimary">{preproc.columns_after}</p>
          <p className="text-xs text-textSecondary mt-1">from {preproc.columns_before}</p>
        </div>

        <div className="p-4 rounded-xl bg-[#06142B]/50 border border-white/5 text-center">
          <p className="text-textSecondary text-xs mb-1">Duplicates Removed</p>
          <p className="text-xl font-semibold text-textPrimary">{preproc.duplicate_rows_removed}</p>
        </div>
      </div>

      {(preproc.preprocessing_steps.length > 0 || issues.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {preproc.preprocessing_steps.length > 0 && (
            <div>
              <h4 className="text-sm font-medium text-textPrimary mb-3">Preprocessing Applied</h4>
              <ul className="space-y-2">
                {preproc.preprocessing_steps.map((step, idx) => (
                  <li key={idx} className="text-sm text-textSecondary flex items-start gap-2">
                    <span className="text-accentCyan mt-1 text-[10px]">▶</span> {step}
                  </li>
                ))}
              </ul>
            </div>
          )}
          
          {issues.length > 0 && (
            <div>
              <h4 className="text-sm font-medium text-textPrimary mb-3">Quality Issues Identified</h4>
              <ul className="space-y-3">
                {issues.map((issue, idx) => (
                  <li key={idx} className="p-3 rounded-lg border border-yellow-500/20 bg-yellow-500/5">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs font-semibold text-yellow-400 uppercase tracking-wider">{issue.severity}</span>
                      <span className="text-xs text-yellow-200/70">{issue.issue_type}</span>
                    </div>
                    <p className="text-sm text-textSecondary">{issue.description}</p>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
