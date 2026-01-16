
import React, { useEffect, useState } from 'react';
import { UserProfile } from '../types';
import { getSavedProfiles, deleteProfile } from '../services/storageService';
import { History, User, Trash2, Clock, Loader2 } from 'lucide-react';

interface ProfileLibraryProps {
  onSelect: (profile: UserProfile) => void;
  currentProfile: UserProfile; // To detect updates
}

const ProfileLibrary: React.FC<ProfileLibraryProps> = ({ onSelect, currentProfile }) => {
  const [profiles, setProfiles] = useState<UserProfile[]>([]);
  const [loading, setLoading] = useState(true);

  // Helper to refresh list
  const loadProfiles = async () => {
    setLoading(true);
    const data = await getSavedProfiles();
    setProfiles(data);
    setLoading(false);
  };

  useEffect(() => {
    loadProfiles();
  }, [currentProfile]); // Refresh if current profile changes (e.g. after save)

  const handleDelete = async (e: React.MouseEvent, profile: UserProfile) => {
    e.stopPropagation();
    if (window.confirm(`确定要删除 "${profile.name || '未命名'}" 的记录吗？`)) {
      setLoading(true);
      const updated = await deleteProfile(profile);
      setProfiles(updated);
      setLoading(false);
    }
  };

  if (loading) return <div className="flex justify-center p-4"><Loader2 className="animate-spin text-ink-800/30" size={20} /></div>;
  if (profiles.length === 0) return null;

  return (
    <div className="w-full mb-8">
      <div className="flex items-center gap-2 mb-3 text-ink-800/60">
        <History size={16} />
        <span className="text-xs font-serif font-bold tracking-widest">历史命盘库</span>
      </div>
      
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-h-48 overflow-y-auto pr-1 custom-scrollbar">
        {profiles.map((p, idx) => (
          <div 
            key={p.id || idx}
            onClick={() => onSelect(p)}
            className="group relative flex items-center p-3 bg-white border border-ink-800/10 rounded-sm hover:border-seal-red cursor-pointer transition-all shadow-sm hover:shadow-md"
          >
            <div className={`w-8 h-8 rounded-full flex items-center justify-center mr-3 ${p.gender === 'male' ? 'bg-ink-900 text-paper-100' : 'bg-seal-red text-paper-100'}`}>
               <span className="font-serif text-xs">{p.gender === 'male' ? '乾' : '坤'}</span>
            </div>
            
            <div className="flex-1 min-w-0">
               <div className="font-serif font-bold text-ink-900 truncate">
                 {p.name || '无名氏'}
               </div>
               <div className="flex items-center text-xs text-ink-800/50 mt-1">
                 <span className="mr-2">{p.birthDate}</span>
                 {p.birthTime && (
                   <span className="flex items-center gap-0.5">
                     <Clock size={10} /> {p.birthTime}
                   </span>
                 )}
               </div>
            </div>

            <button 
              onClick={(e) => handleDelete(e, p)}
              className="opacity-0 group-hover:opacity-100 p-2 text-ink-800/30 hover:text-seal-red transition-opacity"
              title="删除记录"
            >
              <Trash2 size={14} />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ProfileLibrary;
