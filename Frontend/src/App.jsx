import React, { useEffect, useState } from "react";
import LandingPage from "./features/landing/LandingPage";
import AuthModal from "./features/auth/AuthModal";
import { isSupabaseConfigured, supabase } from "./lib/supabaseClient";
import DashboardLayout from "./features/dashboard/DashboardLayout";
import DataIngestionLayout from "./features/dataIngestion/DataIngestionLayout";
import OceanographicLayout from "./features/oceanographicAnalysis/OceanographicLayout";
import SpeciesIdentificationLayout from "./features/speciesIdentification/SpeciesIdentificationLayout";
import SpatialMappingLayout from "./features/spatialMapping/SpatialMappingLayout";
import CrossModuleLayout from "./features/crossModuleAnalysis/CrossModuleLayout";
import ReportsLayout from "./features/reports/ReportsLayout";
import DatasetSearch from "./features/datasetSearch/pages/DatasetSearch";
import { Waves } from "lucide-react";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [session, setSession] = useState(null);
  const [authReady, setAuthReady] = useState(!isSupabaseConfigured);
  const [authOpen, setAuthOpen] = useState(false);
  const [authMode, setAuthMode] = useState("sign-in");
  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");
  const [authNotice, setAuthNotice] = useState("");

  useEffect(() => {
    if (!isSupabaseConfigured || !supabase) {
      setAuthReady(true);
      return;
    }

    let isMounted = true;

    const bootstrapSession = async () => {
      const { data, error } = await supabase.auth.getSession();

      if (!isMounted) {
        return;
      }

      if (error) {
        console.error("Session lookup failed:", error);
      }

      setSession(data.session ?? null);
      setAuthReady(true);
    };

    bootstrapSession();

    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      if (!isMounted) {
        return;
      }

      setSession(nextSession ?? null);
      setAuthReady(true);

      if (nextSession) {
        setAuthOpen(false);
        setAuthError("");
        setAuthNotice("");
      } else {
        setActivePage("Dashboard");
      }
    });

    return () => {
      isMounted = false;
      subscription.unsubscribe();
    };
  }, []);

  const openAuth = (mode = "sign-in") => {
    setAuthMode(mode);
    setAuthError("");
    setAuthNotice("");
    setAuthOpen(true);
  };

  const handleAuthSubmit = async ({ email, password, mode }) => {
    if (!supabase || !isSupabaseConfigured) {
      setAuthError(
        "Add the project URL and anon key in Frontend/.env before signing in.",
      );
      return;
    }

    setAuthLoading(true);
    setAuthError("");
    setAuthNotice("");

    try {
      if (mode === "sign-in") {
        const { error } = await supabase.auth.signInWithPassword({
          email,
          password,
        });

        if (error) {
          throw error;
        }

        return;
      }

      const { data, error } = await supabase.auth.signUp({
        email,
        password,
        options: {
          emailRedirectTo: window.location.origin,
        },
      });

      if (error) {
        throw error;
      }

      if (!data.session) {
        setAuthNotice(
          "Account created. Check your inbox to confirm the email address before signing in.",
        );
        setAuthMode("sign-in");
      }
    } catch (error) {
      setAuthError(
        error?.message || "Authentication failed. Please try again.",
      );
    } finally {
      setAuthLoading(false);
    }
  };

  if (!authReady) {
    return (
      <div className="min-h-screen bg-[#06142B] text-[#E6F7FF] flex items-center justify-center px-6">
        <div className="max-w-md rounded-[2rem] border border-white/10 bg-white/5 p-8 text-center shadow-2xl shadow-cyan-950/30 backdrop-blur-xl">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-cyan-400/10 text-cyan-300">
            <Waves size={28} />
          </div>
          <h1 className="text-2xl font-semibold text-white">
            Loading AquaLink
          </h1>
          <p className="mt-3 text-sm leading-6 text-[#9CC7E6]">
            Restoring your session and preparing the platform.
          </p>
        </div>
      </div>
    );
  }

  if (!session) {
    return (
      <>
        <LandingPage
          onOpenSignIn={() => openAuth("sign-in")}
          onOpenSignUp={() => openAuth("sign-up")}
          isSupabaseConfigured={isSupabaseConfigured}
        />

        <AuthModal
          isOpen={authOpen}
          mode={authMode}
          onModeChange={setAuthMode}
          onClose={() => setAuthOpen(false)}
          onSubmit={handleAuthSubmit}
          loading={authLoading}
          error={authError}
          notice={authNotice}
          isConfigured={isSupabaseConfigured}
        />
      </>
    );
  }

  return (
    <div className="min-h-screen bg-[#040D1D] text-textPrimary font-sans">
      {activePage === "Dashboard" && (
        <DashboardLayout onNavigate={setActivePage} />
      )}
      {activePage === "Data Ingestion" && (
        <DataIngestionLayout onNavigate={setActivePage} />
      )}
      {activePage === "Oceanographic" && (
        <OceanographicLayout onNavigate={setActivePage} />
      )}
      {activePage === "Species Identification" && (
        <SpeciesIdentificationLayout onNavigate={setActivePage} />
      )}
      {activePage === "Spatial Mapping & GIS" && (
        <SpatialMappingLayout onNavigate={setActivePage} />
      )}
      {activePage === "Cross-Module Analysis" && (
        <CrossModuleLayout onNavigate={setActivePage} />
      )}
      {activePage === "Reports" && <ReportsLayout onNavigate={setActivePage} />}
      {activePage === "Dataset Search" && (
        <DatasetSearch onNavigate={setActivePage} />
      )}
      {activePage !== "Dashboard" &&
        activePage !== "Data Ingestion" &&
        activePage !== "Oceanographic" &&
        activePage !== "Species Identification" &&
        activePage !== "Spatial Mapping & GIS" &&
        activePage !== "Cross-Module Analysis" &&
        activePage !== "Reports" &&
        activePage !== "Dataset Search" && (
          <div className="flex flex-col items-center justify-center min-h-screen animate-in fade-in">
            <h1 className="text-2xl text-accentCyan mb-4">
              Module '{activePage}' is under construction
            </h1>
            <button
              onClick={() => setActivePage("Dashboard")}
              className="px-4 py-2 bg-[#0A1F3D] hover:bg-white/5 border border-white/10 rounded-lg text-textPrimary transition-colors"
            >
              Return to Dashboard
            </button>
          </div>
        )}
    </div>
  );
}

export default App;
