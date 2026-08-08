import { isSupabaseConfigured, supabase } from "../../../lib/supabaseClient";

export const authService = {
  isConfigured: isSupabaseConfigured,

  async getSession() {
    if (!isSupabaseConfigured || !supabase) {
      return { session: null, error: null };
    }
    const { data, error } = await supabase.auth.getSession();
    return { session: data?.session ?? null, error };
  },

  async signIn(email, password) {
    if (!isSupabaseConfigured || !supabase) {
      throw new Error(
        "Add the project URL and anon key in Frontend/.env before signing in."
      );
    }
    const { data, error } = await supabase.auth.signInWithPassword({
      email,
      password,
    });
    if (error) throw error;
    return data;
  },

  async signUp(email, password) {
    if (!isSupabaseConfigured || !supabase) {
      throw new Error(
        "Add the project URL and anon key in Frontend/.env before signing up."
      );
    }
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: {
        emailRedirectTo: typeof window !== "undefined" ? window.location.origin : "",
      },
    });
    if (error) throw error;
    return data;
  },

  async signOut() {
    if (!isSupabaseConfigured || !supabase) return;
    const { error } = await supabase.auth.signOut();
    if (error) throw error;
  },
};
