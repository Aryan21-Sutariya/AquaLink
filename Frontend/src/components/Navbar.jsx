import React from "react";
import {
  Waves,
  LayoutDashboard,
  Database,
  Droplets,
  Fish,
  Map,
  GitCompareArrows,
  FileText,
  Bell,
  Search,
  LogOut,
} from "lucide-react";
import { supabase } from "../lib/supabaseClient";

const NavItem = ({ icon: Icon, label, active, onClick }) => (
  <button
    onClick={onClick}
    className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-all duration-300 ${
      active
        ? "bg-panel border border-accentCyan/20 text-accentCyan shadow-[0_0_10px_rgba(0,229,255,0.1)]"
        : "text-textSecondary hover:text-textPrimary hover:bg-white/5"
    }`}
  >
    <Icon size={16} className={active ? "text-accentCyan" : ""} />
    <span className="hidden xl:inline">{label}</span>
  </button>
);

export default function Navbar({ activePage = "Dashboard", onNavigate }) {
  const navItems = [
    {
      icon: LayoutDashboard,
      label: "Dashboard",
      active: activePage === "Dashboard",
    },
    {
      icon: Database,
      label: "Data Ingestion",
      active: activePage === "Data Ingestion",
    },
    {
      icon: Droplets,
      label: "Oceanographic",
      active: activePage === "Oceanographic",
    },
    {
      icon: Fish,
      label: "Species Identification",
      active: activePage === "Species Identification",
    },
    {
      icon: Map,
      label: "Spatial Mapping & GIS",
      active: activePage === "Spatial Mapping & GIS",
    },
    {
      icon: GitCompareArrows,
      label: "Cross-Module Analysis",
      active: activePage === "Cross-Module Analysis",
    },
    { icon: FileText, label: "Reports", active: activePage === "Reports" },
    {
      icon: Search,
      label: "Dataset Search",
      active: activePage === "Dataset Search",
    },
  ];

  return (
    <nav className="glass-panel sticky top-0 z-50 px-4 py-3 flex flex-wrap lg:flex-nowrap items-center justify-between border-b border-white/5 bg-[#06142B]/90 backdrop-blur-lg">
      <div className="flex items-center gap-8">
        <div className="flex items-center gap-2 cursor-pointer">
          <div className="bg-accentCyan/10 p-2 rounded-lg">
            <Waves className="text-accentCyan" size={24} />
          </div>
          <div>
            <h1 className="text-lg font-bold text-accentCyan leading-tight">
              Aqualink
            </h1>
            <p className="text-xs text-textSecondary uppercase tracking-widest font-semibold">
              Nexus
            </p>
          </div>
        </div>

        <div className="hidden lg:flex items-center gap-1">
          {navItems.map((item, idx) => (
            <NavItem
              key={idx}
              {...item}
              onClick={() => onNavigate?.(item.label)}
            />
          ))}
        </div>
      </div>

      <div className="flex items-center gap-4">
        <div className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-medium">
          <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></div>
          All Systems Operational
        </div>

        <button className="relative p-2 rounded-full hover:bg-white/5 text-textSecondary hover:text-textPrimary transition-colors">
          <Bell size={18} />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-accentCyan"></span>
        </button>

        <button
          type="button"
          onClick={() => supabase?.auth.signOut()}
          className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-2 text-xs font-semibold text-textSecondary transition-colors hover:border-accentCyan/40 hover:text-textPrimary"
        >
          <LogOut size={14} />
          <span className="hidden sm:inline">Sign out</span>
        </button>
      </div>
    </nav>
  );
}
