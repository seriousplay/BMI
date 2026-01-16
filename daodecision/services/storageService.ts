import { supabase } from '../supabaseClient';
import { UserProfile, LifeEvent, DivinationRecord, DecadeAnalysisRecord } from '../types';

// --- Profiles (Table: saved_profiles) ---

export const getSavedProfiles = async (): Promise<UserProfile[]> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return [];

    const { data, error } = await supabase
      .from('saved_profiles')
      .select('*')
      .eq('user_id', user.id)
      .order('created_at', { ascending: false });

    if (error) throw error;

    // Map DB fields to camelCase
    return data.map((p: any) => ({
      id: p.id,
      name: p.name,
      birthDate: p.birth_date,
      birthTime: p.birth_time,
      gender: p.gender,
      locationName: p.location_name,
      longitude: p.longitude,
      latitude: p.latitude,
      timezoneOffset: p.timezone_offset
    }));
  } catch (e: any) {
    console.error("Failed to load profiles:", e.message || e);
    return [];
  }
};

export const getLatestProfile = async (): Promise<UserProfile | null> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return null;

    const { data, error } = await supabase
      .from('saved_profiles')
      .select('*')
      .eq('user_id', user.id)
      .order('created_at', { ascending: false })
      .limit(1);

    if (error) throw error;

    // No data found is not an error
    if (!data || data.length === 0) return null;

    const profile = data[0];
    return {
      id: profile.id,
      name: profile.name,
      birthDate: profile.birth_date,
      birthTime: profile.birth_time,
      gender: profile.gender,
      locationName: profile.location_name,
      longitude: profile.longitude,
      latitude: profile.latitude,
      timezoneOffset: profile.timezone_offset
    };
  } catch (e: any) {
    console.error("Get latest profile error:", e);
    return null;
  }
};

export const saveProfile = async (profile: UserProfile): Promise<UserProfile | null> => {
  if (!profile.name && !profile.birthDate) return null;

  // Get user to associate
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return null;

  const dbPayload = {
    user_id: user.id,
    name: profile.name,
    birth_date: profile.birthDate,
    birth_time: profile.birthTime,
    gender: profile.gender,
    location_name: profile.locationName,
    longitude: profile.longitude,
    latitude: profile.latitude,
    timezone_offset: profile.timezoneOffset
  };

  try {
    if (profile.id) {
        // Update existing
        const { data, error } = await supabase
            .from('saved_profiles')
            .update(dbPayload)
            .eq('id', profile.id)
            .select()
            .limit(1);

        if (error) throw error;
        if (!data || data.length === 0) return null;

        const updated = data[0];
        return {
          id: updated.id,
          name: updated.name,
          birthDate: updated.birth_date,
          birthTime: updated.birth_time,
          gender: updated.gender,
          locationName: updated.location_name,
          longitude: updated.longitude,
          latitude: updated.latitude,
          timezoneOffset: updated.timezone_offset
        };
    } else {
        // Create new
        const { data, error } = await supabase
            .from('saved_profiles')
            .insert([dbPayload])
            .select()
            .limit(1);

        if (error) throw error;
        if (!data || data.length === 0) return null;

        const created = data[0];
        return {
          id: created.id,
          name: created.name,
          birthDate: created.birth_date,
          birthTime: created.birth_time,
          gender: created.gender,
          locationName: created.location_name,
          longitude: created.longitude,
          latitude: created.latitude,
          timezoneOffset: created.timezone_offset
        };
    }
  } catch (e) {
    console.error("Save profile error", e);
    return null;
  }
};

export const deleteProfile = async (profile: UserProfile): Promise<UserProfile[]> => {
    if (!profile.id) return await getSavedProfiles();
    try {
        await supabase.from('saved_profiles').delete().eq('id', profile.id);
        return await getSavedProfiles();
    } catch (e) {
        console.error("Delete profile error", e);
        return [];
    }
};

// --- Life Events (Table: life_events) ---

export const getLifeEvents = async (): Promise<LifeEvent[]> => {
    try {
        const { data: { user } } = await supabase.auth.getUser();
        if (!user) return [];

        const { data, error } = await supabase
            .from('life_events')
            .select('*')
            .eq('user_id', user.id)
            .order('year', { ascending: false });
        
        if (error) throw error;
        
        return data.map((e: any) => ({
            id: e.id,
            year: e.year,
            title: e.title,
            description: e.description,
            impact: e.impact,
            type: e.type,
            category: e.category
        }));
    } catch (e) {
        console.error("Get life events error", e);
        return [];
    }
};

export const saveLifeEvent = async (event: LifeEvent): Promise<LifeEvent[]> => {
    try {
        const { data: { user } } = await supabase.auth.getUser();
        if (!user) return [];

        const payload = {
            user_id: user.id,
            year: event.year,
            title: event.title,
            description: event.description,
            impact: event.impact,
            type: event.type,
            category: event.category
        };

        if (event.id) {
            await supabase.from('life_events').update(payload).eq('id', event.id);
        } else {
            await supabase.from('life_events').insert([payload]);
        }
        return await getLifeEvents();
    } catch (e) {
        console.error("Save life event error", e);
        return [];
    }
};

export const deleteLifeEvent = async (id: string): Promise<LifeEvent[]> => {
    try {
        await supabase.from('life_events').delete().eq('id', id);
        return await getLifeEvents();
    } catch (e) {
        console.error("Delete life event error", e);
        return [];
    }
};

// --- Divination Records (Table: divination_records) ---

export const getDivinationHistory = async (): Promise<DivinationRecord[]> => {
    try {
        const { data: { user } } = await supabase.auth.getUser();
        if (!user) return [];

        const { data, error } = await supabase
            .from('divination_records')
            .select('*')
            .eq('user_id', user.id)
            .order('created_at', { ascending: false });

        if (error) throw error;

        return data.map((r: any) => ({
            id: r.id,
            timestamp: new Date(r.created_at).getTime(),
            dateStr: new Date(r.created_at).toLocaleDateString(),
            question: r.question,
            scenario: r.scenario,
            hexagramName: r.hexagram_name,
            lines: r.lines,
            interpretationSummary: r.interpretation_summary,
            fullInterpretation: r.full_interpretation,
            alignmentScore: r.alignment_score,
            userNote: r.user_note,
            pdfUrl: r.pdf_url
        }));
    } catch (e) {
        console.error("Get divination history error", e);
        return [];
    }
};

export const saveDivinationRecord = async (record: DivinationRecord): Promise<string | null> => {
    try {
        const { data: { user } } = await supabase.auth.getUser();
        if (!user) return null;

        const payload = {
            user_id: user.id,
            question: record.question,
            scenario: record.scenario,
            hexagram_name: record.hexagramName,
            lines: record.lines,
            interpretation_summary: record.interpretationSummary,
            full_interpretation: record.fullInterpretation,
            alignment_score: record.alignmentScore
        };

        const { data, error } = await supabase
            .from('divination_records')
            .insert([payload])
            .select()
            .single();
            
        if (error) throw error;
        return data.id;
    } catch (e) {
        console.error("Save divination record error", e);
        return null;
    }
};

export const deleteDivinationRecord = async (id: string): Promise<DivinationRecord[]> => {
    try {
        await supabase.from('divination_records').delete().eq('id', id);
        return await getDivinationHistory();
    } catch (e) {
        console.error("Delete divination record error", e);
        return [];
    }
};

export const uploadDivinationReport = async (blob: Blob, recordId: string): Promise<string | null> => {
    try {
        const { data: { user } } = await supabase.auth.getUser();
        if (!user) return null;

        const fileName = `${user.id}/${recordId}.pdf`;
        const { error: uploadError } = await supabase.storage
            .from('divination-reports')
            .upload(fileName, blob, {
                contentType: 'application/pdf',
                upsert: true
            });

        if (uploadError) throw uploadError;

        const { data: { publicUrl } } = supabase.storage
            .from('divination-reports')
            .getPublicUrl(fileName);
            
        return publicUrl;
    } catch (e) {
        console.error("Upload report error", e);
        return null;
    }
};

export const updateDivinationPdf = async (id: string, pdfUrl: string): Promise<void> => {
    try {
        await supabase
            .from('divination_records')
            .update({ pdf_url: pdfUrl })
            .eq('id', id);
    } catch (e) {
        console.error("Update PDF URL error", e);
    }
};

export const updateDivinationNote = async (id: string, note: string): Promise<void> => {
    try {
        await supabase
            .from('divination_records')
            .update({ user_note: note })
            .eq('id', id);
    } catch (e) {
        console.error("Update note error", e);
    }
};

// --- Decade Analysis (Table: decade_analyses) ---

export const getDecadeAnalysis = async (startYear: number): Promise<DecadeAnalysisRecord | null> => {
    try {
        const { data: { user } } = await supabase.auth.getUser();
        if (!user) return null;

        const { data, error } = await supabase
            .from('decade_analyses')
            .select('*')
            .eq('user_id', user.id)
            .eq('start_year', startYear)
            .limit(1);

        if (error) throw error;

        // No data found is not an error
        if (!data || data.length === 0) return null;

        const record = data[0];
        return {
            id: record.id,
            startYear: record.start_year,
            summary: record.summary,
            socialContext: record.social_context,
            energyField: record.energy_field,
            consciousness: record.consciousness
        };
    } catch (e) {
        console.error("Get decade analysis error", e);
        return null;
    }
};

export const saveDecadeAnalysis = async (record: DecadeAnalysisRecord): Promise<DecadeAnalysisRecord | null> => {
    try {
        const { data: { user } } = await supabase.auth.getUser();
        if (!user) return null;

        const payload = {
            user_id: user.id,
            start_year: record.startYear,
            summary: record.summary,
            social_context: record.socialContext,
            energy_field: record.energyField,
            consciousness: record.consciousness,
            updated_at: new Date().toISOString()
        };

        const { data, error } = await supabase
            .from('decade_analyses')
            .upsert(payload, { onConflict: 'user_id, start_year' })
            .select()
            .single();

        if (error) throw error;

        return {
            id: data.id,
            startYear: data.start_year,
            summary: data.summary,
            socialContext: data.social_context,
            energyField: data.energy_field,
            consciousness: data.consciousness
        };
    } catch (e) {
        console.error("Save decade analysis error", e);
        return null;
    }
};
