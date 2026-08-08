import React, { useEffect, useRef, useState } from "react";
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
  ChevronDown,
  ShieldCheck,
  Menu,
  X,
} from "lucide-react";
import { supabase } from "../lib/supabaseClient";

export default function Navbar({ activePage = "Dashboard", onNavigate }) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [profileDropdownOpen, setProfileDropdownOpen] = useState(false);
  const [userEmail, setUserEmail] = useState("user@aqualink.org");
  const dropdownRef = useRef(null);

  useEffect(() => {
    const fetchUser = async () => {
      if (!supabase) return;
      const { data } = await supabase.auth.getSession();
      if (data?.session?.user?.email) {
        setUserEmail(data.session.user.email);
      }
    };
    fetchUser();

    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setProfileDropdownOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const navItems = [
    {
      icon: LayoutDashboard,
      label: "Dashboard",
      page: "Dashboard",
    },
    {
      icon: Database,
      label: "Data Ingestion",
      shortLabel: "Ingestion",
      page: "Data Ingestion",
    },
    {
      icon: Droplets,
      label: "Oceanographic",
      shortLabel: "Oceanographic",
      page: "Oceanographic",
    },
    {
      icon: Fish,
      label: "Species ID",
      page: "Species Identification",
    },
    {
      icon: Map,
      label: "Spatial GIS",
      page: "Spatial Mapping & GIS",
    },
    {
      icon: GitCompareArrows,
      label: "Cross-Module",
      page: "Cross-Module Analysis",
    },
    {
      icon: FileText,
      label: "Reports",
      page: "Reports",
    },
    {
      icon: Search,
      label: "Dataset Search",
      shortLabel: "Search",
      page: "Dataset Search",
    },
  ];

  const handleNavClick = (page) => {
    onNavigate?.(page);
    setMobileMenuOpen(false);
  };

  const handleSignOut = async () => {
    setProfileDropdownOpen(false);
    if (supabase) {
      await supabase.auth.signOut();
    }
  };

  const initialLetter = userEmail ? userEmail.charAt(0).toUpperCase() : "A";

  return (
    <nav className="sticky top-0 z-50 border-b border-cyan-500/15 bg-[#040D1A]/95 backdrop-blur-xl px-4 py-2.5 sm:px-6 shadow-xl shadow-black/50">
      <div className="mx-auto flex max-w-[1700px] items-center justify-between gap-4">
        
        {/* Left: Brand Logo (Shrink 0 to prevent overlap) */}
        <button
          type="button"
          onClick={() => handleNavClick("Dashboard")}
          className="group flex items-center gap-2.5 shrink-0 text-left focus:outline-none"
          title="Return to Dashboard"
        >
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-cyan-500/15 text-cyan-300 border border-cyan-400/25 shadow-md shadow-cyan-950/40 group-hover:bg-cyan-500/25 transition-all">
            <Waves size={20} />
          </div>
          <div className="flex items-center gap-1.5">
            <span className="text-base font-bold tracking-tight text-white group-hover:text-cyan-300 transition-colors">
              AquaLink
            </span>
            <span className="hidden sm:inline-block rounded bg-cyan-400/15 px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-wider text-cyan-300 border border-cyan-400/20">
              Nexus
            </span>
          </div>
        </button>

        {/* Center: Navigation Links (Flex container with gap, no overlap) */}
        <div className="hidden lg:flex items-center justify-center gap-1 xl:gap-1.5 flex-1 min-w-0 px-2">
          {navItems.map((item) => {
            const isActive = activePage === item.page;
            const Icon = item.icon;
            const displayLabel = item.shortLabel || item.label;

            return (
              <button
                key={item.page}
                type="button"
                onClick={() => handleNavClick(item.page)}
                className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-xl text-xs font-medium transition-all duration-200 shrink-0 whitespace-nowrap ${
                  isActive
                    ? "bg-cyan-500/20 border border-cyan-400/35 text-cyan-300 shadow-[0_0_12px_rgba(34,211,238,0.18)] font-semibold"
                    : "text-slate-300 hover:text-white hover:bg-white/10"
                }`}
                title={item.label}
              >
                <Icon
                  size={15}
                  className={isActive ? "text-cyan-300" : "text-slate-400"}
                />
                <span>{displayLabel}</span>
              </button>
            );
          })}
        </div>

        {/* Right: Controls & Profile (Shrink 0 to prevent overlap) */}
        <div className="flex items-center gap-2.5 shrink-0">
          
          {/* Notifications Bell */}
          <button
            type="button"
            className="relative rounded-xl border border-white/10 bg-white/5 p-2 text-slate-300 transition-colors hover:bg-white/10 hover:text-white focus:outline-none"
            title="Notifications"
          >
            <Bell size={17} />
            <span className="absolute top-1.5 right-1.5 h-2 w-2 rounded-full bg-cyan-400 ring-2 ring-[#040D1A]"></span>
          </button>

          {/* User Profile Initial Circle & Dropdown */}
          <div className="relative" ref={dropdownRef}>
            <button
              type="button"
              onClick={() => setProfileDropdownOpen((prev) => !prev)}
              className="flex items-center gap-1.5 rounded-full border border-cyan-400/30 bg-cyan-500/10 p-1 pr-2 transition-all hover:bg-cyan-500/20 hover:border-cyan-400/50 focus:outline-none shadow-sm shadow-cyan-950/30"
              title="Account Options"
            >
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-gradient-to-tr from-cyan-500 to-teal-400 text-xs font-bold text-white shadow-md">
                {initialLetter}
              </div>
              <ChevronDown
                size={14}
                className={`text-cyan-300 transition-transform duration-200 ${
                  profileDropdownOpen ? "rotate-180" : ""
                }`}
              />
            </button>

            {/* Profile Dropdown Popover */}
            {profileDropdownOpen && (
              <div className="absolute right-0 mt-2 w-64 rounded-2xl border border-cyan-500/20 bg-[#07172E] p-3.5 text-white shadow-2xl shadow-black/90 backdrop-blur-2xl animate-in fade-in zoom-in-95 duration-150">
                {/* Account Details Header */}
                <div className="flex items-center gap-3 rounded-xl bg-white/5 p-2.5 border border-white/5">
                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-gradient-to-tr from-cyan-500 to-teal-400 text-sm font-bold text-white shadow-md">
                    {initialLetter}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-xs font-semibold text-white">
                      {userEmail}
                    </p>
                    <div className="mt-0.5 inline-flex items-center gap-1 text-[10px] font-medium text-cyan-300">
                      <ShieldCheck size={11} /> AquaLink Analyst
                    </div>
                  </div>
                </div>

                {/* Account Details Info */}
                <div className="my-2.5 space-y-1 px-1 text-xs text-slate-300">
                  <div className="flex justify-between py-1 border-b border-white/5">
                    <span className="text-slate-400">Workspace</span>
                    <span className="font-medium text-cyan-200">Nexus Platform</span>
                  </div>
                  <div className="flex justify-between py-1">
                    <span className="text-slate-400">Status</span>
                    <span className="font-medium text-emerald-400">Active Session</span>
                  </div>
                </div>

                {/* Divider */}
                <div className="my-1 border-t border-white/10" />

                {/* Sign Out Button */}
                <button
                  type="button"
                  onClick={handleSignOut}
                  className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-xs font-semibold text-rose-300 transition-colors hover:bg-rose-500/15 hover:text-rose-200"
                >
                  <LogOut size={15} />
                  <span>Sign out of account</span>
                </button>
              </div>
            )}
          </div>

          {/* Mobile Hamburger Toggle for Small Screens */}
          <button
            type="button"
            onClick={() => setMobileMenuOpen((prev) => !prev)}
            className="inline-flex lg:hidden items-center justify-center rounded-xl border border-white/10 bg-white/5 p-2 text-slate-300 hover:bg-white/10 hover:text-white"
            aria-label="Toggle navigation menu"
          >
            {mobileMenuOpen ? <X size={18} /> : <Menu size={18} />}
          </button>
        </div>
      </div>

      {/* Mobile Drawer Dropdown */}
      {mobileMenuOpen && (
        <div className="lg:hidden mt-3 border-t border-cyan-500/15 pt-3 pb-2 animate-in fade-in slide-in-from-top-2">
          <div className="grid gap-1 px-1">
            {navItems.map((item) => {
              const isActive = activePage === item.page;
              const Icon = item.icon;
              return (
                <button
                  key={item.page}
                  type="button"
                  onClick={() => handleNavClick(item.page)}
                  className={`flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-medium transition-all ${
                    isActive
                      ? "bg-cyan-500/20 text-cyan-300 border border-cyan-400/30 font-semibold"
                      : "text-slate-300 hover:text-white hover:bg-white/5"
                  }`}
                >
                  <Icon size={16} className={isActive ? "text-cyan-300" : "text-slate-400"} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </div>

          <div className="mt-3 flex items-center justify-between border-t border-white/10 pt-3 px-2">
            <span className="text-xs text-slate-400 truncate max-w-[180px]">
              {userEmail}
            </span>

            <button
              type="button"
              onClick={handleSignOut}
              className="inline-flex items-center gap-1.5 rounded-lg border border-rose-500/20 bg-rose-500/10 px-3 py-1.5 text-xs font-semibold text-rose-300 hover:bg-rose-500/20"
            >
              <LogOut size={13} />
              <span>Sign out</span>
            </button>
          </div>
        </div>
      )}
    </nav>
  );
}
