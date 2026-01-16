import React, { useState, useEffect } from 'react';
import { UserProfile } from '../types';
import { saveProfile } from '../services/storageService';
import { resolveLocationInfo } from '../services/geminiService';
import { InputValidator } from '../utils/inputValidator';
import { AppError } from '../utils/errorHandler';
import ProfileLibrary from './ProfileLibrary';
import AIConfigView from './AIConfigView';
import { Globe, Save, Loader2, User, UserCircle, MapPin, Calendar, Clock, Edit2, X, Sparkles, Navigation, Lock, Cpu, AlertTriangle } from 'lucide-react';

interface ProfileSettingsProps {
  user: UserProfile;
  onUpdate: (updatedProfile: UserProfile) => void;
}

const TIMEZONES = Array.from({ length: 27 }, (_, i) => i - 12);

const ProfileSettings: React.FC<ProfileSettingsProps> = ({ user, onUpdate }) => {
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState<UserProfile>(user);
  const [isSaving, setIsSaving] = useState(false);
  const [showLibrary, setShowLibrary] = useState(false);
  const [showAIConfig, setShowAIConfig] = useState(false);
  const [validationError, setValidationError] = useState<string | null>(null);

  const [isResolvingLocation, setIsResolvingLocation] = useState(false);
  const [showManualLocation, setShowManualLocation] = useState(false);

  // Auto-open edit mode if profile is empty (new user)
  useEffect(() => {
    if (!user.name && !user.birthDate) {
      setIsEditing(true);
    }
    setFormData(user);
  }, [user]);

  const handleChange = (field: keyof UserProfile, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleCityBlur = async () => {
    if (!formData.locationName || formData.locationName.trim() === '') return;
    
    // Don't re-fetch if we already have coordinates and the name hasn't changed drastically (simple heuristic)
    // Actually, user might want to correct it, so let's allow fetching if they focus out.
    // To avoid excessive API calls, we could check if lat/lon are 0 or empty? 
    // But let's just trigger it to be helpful. 
    
    setIsResolvingLocation(true);
    try {
      const info = await resolveLocationInfo(formData.locationName);
      if (info) {
        setFormData(prev => ({
          ...prev,
          longitude: info.longitude,
          latitude: info.latitude,
          timezoneOffset: info.timezoneOffset
        }));
      }
    } catch (e) {
      console.error("Location lookup failed", e);
    } finally {
      setIsResolvingLocation(false);
    }
  };

  const handleSave = async () => {
    // Clear previous errors
    setValidationError(null);

    // Basic checks
    if (!formData.name || !formData.birthDate) {
      setValidationError("请填写姓名和出生日期");
      return;
    }

    // Comprehensive validation using InputValidator
    try {
      InputValidator.validateUserProfile(formData);
    } catch (error: any) {
      if (error instanceof AppError) {
        setValidationError(error.userMessage);
      } else {
        setValidationError(error.message || "验证失败，请检查输入");
      }
      return;
    }

    // Save if validation passes
    setIsSaving(true);
    const saved = await saveProfile(formData);
    setIsSaving(false);
    if (saved) {
      onUpdate(saved);
      setIsEditing(false);
    }
  };

  const handleLibrarySelect = (profile: UserProfile) => {
    setFormData(profile);
    if (!isEditing) {
        onUpdate(profile);
        setShowLibrary(false);
    }
  };

  const handleAIConfigClose = () => {
    setShowAIConfig(false);
  };

  return (
    <div className="w-full max-w-4xl mx-auto py-12 animate-fade-in-up px-4 pb-32">
      <div className="text-center mb-12">
        <div className="relative inline-block">
            <UserCircle size={64} className="text-seal-red mb-4 opacity-80" />
            <div className="absolute inset-0 bg-seal-red/20 blur-xl rounded-full -z-10 animate-pulse"></div>
        </div>
        <h2 className="text-4xl font-serif font-black text-ink-900 tracking-widest mb-2">元神档案</h2>
        <p className="font-display text-xs font-bold text-ink-800/40 tracking-[0.3em] uppercase">Identity & Origin</p>
      </div>

      {/* Main Card: Read-Only View */}
      <div className="bg-white/90 backdrop-blur-xl rounded-sm shadow-glass border border-ink-800/5 overflow-hidden relative min-h-[400px]">
         {/* Background Decoration */}
         <div className="absolute top-0 right-0 p-12 opacity-[0.03] pointer-events-none">
            <UserCircle size={300} />
         </div>

         {/* Toolbar */}
         <div className="flex justify-between items-center p-6 border-b border-ink-800/5 bg-paper-50/50 relative z-10">
             <div className="flex items-center gap-2">
                <span className="w-2 h-2 bg-seal-red rounded-full animate-pulse"></span>
                <span className="text-[10px] font-display font-bold text-ink-800/40 tracking-widest uppercase">当前命主</span>
             </div>
             <div className="flex gap-4">
                <button 
                  onClick={() => setShowAIConfig(!showAIConfig)}
                  className="text-xs font-serif text-ink-800/50 underline hover:text-seal-red transition-colors flex items-center gap-1"
                >
                  <Cpu size={14} />
                  {showAIConfig ? "收起AI配置" : "AI模型配置"}
                </button>
                <button 
                  onClick={() => setShowLibrary(!showLibrary)}
                  className="text-xs font-serif text-ink-800/50 underline hover:text-seal-red transition-colors flex items-center gap-1"
                >
                  <UserCircle size={14} />
                  {showLibrary ? "收起历史档案" : "切换历史档案"}
                </button>
             </div>
        </div>

        {showAIConfig && (
            <div className="bg-paper-100 p-6 border-b border-ink-800/10 animate-fade-in relative z-20">
                <AIConfigView onClose={() => setShowAIConfig(false)} onSave={() => setShowAIConfig(false)} />
            </div>
        )}

        {showLibrary && !showAIConfig && (
            <div className="bg-paper-100 p-6 border-b border-ink-800/10 animate-fade-in relative z-20">
                <ProfileLibrary onSelect={handleLibrarySelect} currentProfile={user} />
            </div>
        )}

        <div className="p-8 md:p-12 relative z-10">
           <div className="flex flex-col md:flex-row gap-12 items-start">
              
              {/* Avatar / Summary */}
              <div className="w-full md:w-1/3 flex flex-col items-center text-center space-y-4 border-b md:border-b-0 md:border-r border-ink-800/10 pb-8 md:pb-0 md:pr-12">
                 <div className="w-32 h-32 rounded-full bg-paper-200 border border-ink-800/10 flex items-center justify-center mb-2 shadow-inner">
                    <span className="font-serif text-5xl text-ink-800/20 font-black">
                        {user.name ? user.name[0] : '?'}
                    </span>
                 </div>
                 <div>
                    <h3 className="text-2xl font-serif font-black text-ink-900 mb-1">{user.name || '未命名'}</h3>
                    <span className="inline-block px-3 py-1 bg-ink-900 text-paper-100 text-[10px] tracking-widest uppercase rounded-full">
                        {user.gender === 'male' ? '乾造 (Male)' : '坤造 (Female)'}
                    </span>
                 </div>
              </div>

              {/* Details Grid */}
              <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-x-12 gap-y-8">
                 <div className="space-y-1">
                    <label className="text-[9px] font-display font-bold text-ink-800/30 tracking-widest uppercase flex items-center gap-2">
                        <Calendar size={12} /> Birth Date
                    </label>
                    <p className="font-serif text-xl text-ink-900 font-bold">{user.birthDate || '---'}</p>
                 </div>
                 
                 <div className="space-y-1">
                    <label className="text-[9px] font-display font-bold text-ink-800/30 tracking-widest uppercase flex items-center gap-2">
                        <Clock size={12} /> Birth Time
                    </label>
                    <p className="font-serif text-xl text-ink-900 font-bold">{user.birthTime || '未知'}</p>
                 </div>

                 <div className="space-y-1">
                    <label className="text-[9px] font-display font-bold text-ink-800/30 tracking-widest uppercase flex items-center gap-2">
                        <MapPin size={12} /> Birth Location
                    </label>
                    <p className="font-serif text-lg text-ink-900">
                        {user.locationName || '未设置'}
                    </p>
                    {user.longitude && <p className="text-xs text-ink-800/40 font-mono">E {user.longitude.toFixed(2)}°</p>}
                 </div>

                 <div className="space-y-1">
                    <label className="text-[9px] font-display font-bold text-ink-800/30 tracking-widest uppercase flex items-center gap-2">
                        <Globe size={12} /> Timezone
                    </label>
                    <p className="font-serif text-lg text-ink-900">
                        UTC {user.timezoneOffset && user.timezoneOffset >= 0 ? '+' : ''}{user.timezoneOffset}
                    </p>
                 </div>
              </div>
           </div>

           <div className="mt-12 flex justify-center">
              <button 
                onClick={() => { setFormData(user); setIsEditing(true); }}
                className="group flex items-center gap-3 px-8 py-3 bg-ink-900 text-paper-50 rounded-sm hover:bg-seal-red transition-all shadow-lg hover:shadow-xl hover:-translate-y-0.5"
              >
                 <Edit2 size={16} />
                 <span className="font-display text-xs font-bold tracking-[0.2em] uppercase">Edit Profile Data</span>
              </button>
           </div>
        </div>
      </div>

      <div className="mt-8 text-center text-ink-800/30 text-xs font-serif max-w-lg mx-auto leading-relaxed">
        * 元神档案决定了所有八字排盘与大运推演的基准。请确保生辰时间准确（推荐精确到分钟）。
      </div>

      {/* Edit Modal */}
      {isEditing && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-ink-900/60 backdrop-blur-sm animate-fade-in">
           <div className="w-full max-w-3xl bg-paper-100 rounded-sm shadow-2xl border border-ink-800/10 flex flex-col max-h-[90vh] overflow-hidden">
              
              {/* Modal Header */}
              <div className="flex items-center justify-between p-6 border-b border-ink-800/5 bg-white">
                 <div className="flex items-center gap-3">
                    <Sparkles size={18} className="text-seal-red" />
                    <h3 className="font-serif font-black text-xl text-ink-900">更新本命信息</h3>
                 </div>
                 {!(!user.name && !user.birthDate) && ( // Don't allow closing if it's a forced initial setup
                    <button onClick={() => setIsEditing(false)} className="p-2 hover:bg-paper-200 rounded-full text-ink-800/50 transition-colors">
                        <X size={20} />
                    </button>
                 )}
              </div>

              {/* Modal Body - Scrollable */}
              <div className="overflow-y-auto p-8 md:p-12 space-y-12 bg-white/50 custom-scrollbar">
                 {/* Section 1: Identity */}
                <div className="space-y-6">
                    <h3 className="text-sm font-display font-bold text-ink-800/40 uppercase tracking-[0.2em] flex items-center gap-3 border-b border-ink-800/5 pb-2">
                        <User size={14} /> Identity
                    </h3>
                    <div className="grid md:grid-cols-2 gap-8">
                    <div className="space-y-2">
                        <label className="text-[10px] font-bold text-ink-900 tracking-wider uppercase">Name</label>
                        <input 
                        type="text" 
                        value={formData.name} 
                        onChange={(e) => handleChange('name', e.target.value)} 
                        className="w-full bg-paper-50 border border-ink-800/10 py-3 px-4 font-serif text-lg text-ink-900 focus:border-seal-red focus:ring-1 focus:ring-seal-red outline-none transition-colors rounded-sm" 
                        placeholder="您的姓名" 
                        />
                    </div>
                    <div className="space-y-2">
                        <label className="text-[10px] font-bold text-ink-900 tracking-wider uppercase">Gender</label>
                        <div className="flex gap-4">
                        {['male', 'female'].map((g) => (
                            <button
                            key={g}
                            onClick={() => handleChange('gender', g)}
                            className={`flex-1 py-3 border rounded-sm font-serif text-sm transition-all ${formData.gender === g ? 'bg-ink-900 text-paper-50 border-ink-900 shadow-md' : 'bg-white border-ink-800/10 text-ink-800/50 hover:border-ink-800/30'}`}
                            >
                            {g === 'male' ? '乾造 (Male)' : '坤造 (Female)'}
                            </button>
                        ))}
                        </div>
                    </div>
                    </div>
                </div>

                {/* Section 2: Birth Time */}
                <div className="space-y-6">
                    <h3 className="text-sm font-display font-bold text-ink-800/40 uppercase tracking-[0.2em] flex items-center gap-3 border-b border-ink-800/5 pb-2">
                        <Clock size={14} /> Birth Data
                    </h3>
                    <div className="grid md:grid-cols-2 gap-8">
                    <div className="space-y-2">
                        <label className="text-[10px] font-bold text-ink-900 tracking-wider uppercase">Date (Gregorian)</label>
                        <input 
                            type="date" 
                            value={formData.birthDate} 
                            onChange={(e) => handleChange('birthDate', e.target.value)} 
                            className="w-full bg-paper-50 border border-ink-800/10 py-3 px-4 font-serif text-lg focus:border-seal-red focus:ring-1 focus:ring-seal-red outline-none transition-colors rounded-sm" 
                        />
                    </div>
                    <div className="space-y-2">
                        <label className="text-[10px] font-bold text-ink-900 tracking-wider uppercase">Time</label>
                        <input
                            type="time"
                            value={formData.birthTime}
                            onChange={(e) => handleChange('birthTime', e.target.value)}
                            className="w-full bg-paper-50 border border-ink-800/10 py-3 px-4 font-serif text-lg focus:border-seal-red focus:ring-1 focus:ring-seal-red outline-none transition-colors rounded-sm"
                        />
                    </div>
                    </div>

                    {/* Local Time Warning - Dynamic based on timezone */}
                    {formData.timezoneOffset !== undefined && formData.timezoneOffset !== 8 && (
                      <div className="col-span-1 md:col-span-2 bg-amber-50/80 border border-amber-300/40 p-4 rounded-sm flex items-start gap-3 animate-fade-in">
                        <AlertTriangle size={18} className="text-amber-700 mt-0.5 flex-shrink-0" />
                        <div className="text-xs text-amber-900/90 font-serif leading-relaxed space-y-1">
                          <p className="font-bold">⚠️ 请输入当地时间，非北京时间</p>
                          <p>
                            您选择的出生地时区为 UTC{formData.timezoneOffset >= 0 ? '+' : ''}{formData.timezoneOffset}，
                            {formData.timezoneOffset < 8
                              ? `当地时间比北京时间早约 ${8 - formData.timezoneOffset} 小时`
                              : `当地时间比北京时间晚约 ${formData.timezoneOffset - 8} 小时`
                            }。
                          </p>
                          <p className="text-amber-800/70 text-[11px]">
                            例如：{formData.locationName || '该地'} 当地时间 {formData.timezoneOffset < 8 ? '19:30' : '22:30'} = 北京时间 {formData.timezoneOffset < 8 ? (19.5 + (8 - formData.timezoneOffset)).toFixed(0) + ':30' : (22.5 - (formData.timezoneOffset - 8)).toFixed(0) + ':30'}
                          </p>
                        </div>
                      </div>
                    )}
                </div>

                {/* Section 3: Location */}
                <div className="space-y-6">
                    <h3 className="text-sm font-display font-bold text-ink-800/40 uppercase tracking-[0.2em] flex items-center gap-3 border-b border-ink-800/5 pb-2">
                        <MapPin size={14} /> Location & Solar Time
                    </h3>
                    <div className="bg-seal-red/5 border border-seal-red/10 p-4 rounded-sm mb-4 flex items-start gap-3">
                        <Sparkles size={16} className="text-seal-red mt-0.5 flex-shrink-0" />
                        <p className="text-xs text-seal-red/80 font-serif leading-relaxed">
                        输入出生城市后，系统将自动匹配经纬度与时区，用于计算“真太阳时”以确保排盘精准。
                        </p>
                    </div>
                    
                    <div className="space-y-4">
                        <div className="space-y-2 relative">
                            <label className="text-[10px] font-bold text-ink-900 tracking-wider uppercase">City / Place of Birth</label>
                            <div className="relative">
                                <input 
                                    type="text" 
                                    value={formData.locationName || ''} 
                                    onChange={(e) => handleChange('locationName', e.target.value)} 
                                    onBlur={handleCityBlur}
                                    className="w-full bg-paper-50 border border-ink-800/10 py-3 px-4 pr-12 font-serif text-lg focus:border-seal-red focus:ring-1 focus:ring-seal-red outline-none transition-colors rounded-sm" 
                                    placeholder="请输入出生城市 (e.g. 北京, London)"
                                />
                                {isResolvingLocation && (
                                    <div className="absolute right-4 top-1/2 -translate-y-1/2">
                                        <Loader2 className="animate-spin text-seal-red" size={20} />
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* Auto-filled details */}
                        <div className={`transition-all duration-500 overflow-hidden ${formData.longitude !== undefined ? 'max-h-64 opacity-100' : 'max-h-0 opacity-0'}`}>
                           <div className="bg-paper-200/50 border border-ink-800/5 rounded-sm p-4 grid grid-cols-2 gap-4 relative">
                               <div className="col-span-2 flex justify-between items-center pb-2 border-b border-ink-800/5">
                                    <span className="text-[10px] uppercase tracking-widest text-seal-red font-bold flex items-center gap-2">
                                        <Navigation size={12} /> Auto-Detected Coordinates
                                    </span>
                                    <button 
                                      onClick={() => setShowManualLocation(!showManualLocation)}
                                      className="text-[9px] underline text-ink-800/40 hover:text-ink-900"
                                    >
                                        {showManualLocation ? "Hide Details" : "Edit Manually"}
                                    </button>
                               </div>
                               
                               <div className={showManualLocation ? "" : "pointer-events-none opacity-80"}>
                                   <label className="text-[9px] font-bold text-ink-800/50 tracking-wider uppercase mb-1 block">Longitude</label>
                                   <div className="font-mono text-ink-900 bg-white/50 px-2 py-1 rounded border border-transparent focus-within:border-ink-800/10">
                                       {showManualLocation ? (
                                           <input 
                                             type="number" 
                                             step="0.01"
                                             value={formData.longitude || 0}
                                             onChange={(e) => handleChange('longitude', parseFloat(e.target.value))}
                                             className="w-full bg-transparent outline-none"
                                           />
                                       ) : (
                                           <span className="flex items-center gap-2">{formData.longitude?.toFixed(4)}° E <Lock size={10} className="opacity-30"/></span>
                                       )}
                                   </div>
                               </div>

                               <div className={showManualLocation ? "" : "pointer-events-none opacity-80"}>
                                   <label className="text-[9px] font-bold text-ink-800/50 tracking-wider uppercase mb-1 block">Timezone</label>
                                   <div className="font-serif text-ink-900 bg-white/50 px-2 py-1 rounded border border-transparent focus-within:border-ink-800/10">
                                       {showManualLocation ? (
                                            <select 
                                                value={formData.timezoneOffset} 
                                                onChange={(e) => handleChange('timezoneOffset', Number(e.target.value))} 
                                                className="w-full bg-transparent outline-none appearance-none"
                                            >
                                                {TIMEZONES.map((offset) => (
                                                <option key={offset} value={offset}>
                                                    UTC {offset >= 0 ? '+' : ''}{offset}
                                                </option>
                                                ))}
                                            </select>
                                       ) : (
                                            <span className="flex items-center gap-2">UTC {formData.timezoneOffset && formData.timezoneOffset >= 0 ? '+' : ''}{formData.timezoneOffset} <Lock size={10} className="opacity-30"/></span>
                                       )}
                                   </div>
                               </div>
                           </div>
                        </div>
                    </div>
                </div>
              </div>

              {/* Modal Footer */}
              <div className="p-6 border-t border-ink-800/5 bg-paper-50">
                 {validationError && (
                   <div className="mb-4 bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-sm text-sm">
                     <p className="font-serif">{validationError}</p>
                   </div>
                 )}
                 <div className="flex justify-end gap-4">
                   {!(!user.name && !user.birthDate) && (
                      <button
                          onClick={() => setIsEditing(false)}
                          className="px-8 py-3 border border-ink-800/10 hover:bg-white text-ink-800/60 font-display font-bold text-xs uppercase tracking-widest transition-colors rounded-sm"
                      >
                          Cancel
                      </button>
                   )}
                   <button
                      onClick={handleSave}
                      disabled={isSaving}
                      className="px-10 py-3 bg-seal-red text-paper-50 font-display font-bold text-xs tracking-widest uppercase hover:bg-seal-red-light transition-all shadow-lg rounded-sm flex items-center gap-2 disabled:opacity-50"
                   >
                      {isSaving ? <Loader2 className="animate-spin" size={16}/> : <Save size={16} />}
                      Save Changes
                   </button>
                 </div>
              </div>
           </div>
        </div>
      )}
    </div>
  );
};

export default ProfileSettings;
