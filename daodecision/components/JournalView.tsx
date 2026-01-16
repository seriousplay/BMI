
import React, { useEffect, useState } from 'react';
import { DivinationRecord } from '../types';
import { getDivinationHistory, deleteDivinationRecord } from '../services/storageService';
import { Trash2, BookOpen, Loader2, FileText, Download, ChevronDown, ChevronUp, Feather } from 'lucide-react';

const JournalView: React.FC = () => {
  const [records, setRecords] = useState<DivinationRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [expandedId, setExpandedId] = useState<string | null>(null);

  useEffect(() => {
    const load = async () => {
      const data = await getDivinationHistory();
      setRecords(data);
      setLoading(false);
    };
    load();
  }, []);

  const handleDelete = async (id: string) => {
    if (window.confirm("确定要移除这条手札吗？因果已录，删除仅为心净。")) {
      setLoading(true);
      const updated = await deleteDivinationRecord(id);
      setRecords(updated);
      setLoading(false);
    }
  };

  const toggleExpand = (id: string) => {
    setExpandedId(expandedId === id ? null : id);
  };

  const parseInlineStyles = (text: string) => {
    return text.split(/(\*\*.*?\*\*)/).map((part, index) => 
      part.startsWith('**') && part.endsWith('**') ? (
        <span key={index} className="font-bold text-seal-red/90 border-b border-seal-red/20 pb-0.5 mx-1">
          {part.slice(2, -2)}
        </span>
      ) : part
    );
  };

  const formatText = (text: string) => {
    if (!text) return <div className="p-8 text-center text-ink-800/40 italic font-serif bg-paper-200/30 rounded-sm">“暂无完整卦辞记录，请参考摘要锦囊。”</div>;
    
    return text.split('\n').map((line, i) => {
      const trimmed = line.trim();
      if (!trimmed) return <div key={i} className="h-4" />;
      
      if (trimmed.startsWith('# ')) {
        const title = trimmed.replace('# ', '');
        return (
          <div key={i} className="mt-12 mb-6 group">
             <span className="block font-display text-[9px] font-bold text-seal-red tracking-[0.3em] uppercase mb-2 opacity-60">Chapter</span>
             <h2 className="font-serif font-black text-2xl text-ink-900 leading-tight relative inline-block">
               {title}
               <span className="absolute -bottom-1 left-0 w-full h-px bg-ink-800/10"></span>
             </h2>
          </div>
        );
      }
      
      if (trimmed.startsWith('## ')) {
        return (
          <h3 key={i} className="font-serif font-bold text-lg mt-8 mb-4 text-ink-800 flex items-center gap-3">
            <span className="w-4 h-px bg-ink-800/30"></span>
            {trimmed.replace('## ', '')}
          </h3>
        );
      }
      
      if (trimmed.startsWith('>')) {
        return (
          <blockquote key={i} className="relative p-6 my-6 bg-paper-200/40 border-l-2 border-seal-red/20 rounded-r-sm">
             <p className="font-serif italic text-base text-ink-800/80 leading-relaxed">
               {parseInlineStyles(trimmed.replace('>', '').trim())}
             </p>
          </blockquote>
        );
      }

      // List Item Support
      if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {
        return (
          <div key={i} className="flex gap-3 mb-2 ml-2">
            <span className="text-seal-red mt-2 text-[10px] flex-shrink-0">•</span>
            <p className="font-serif text-[1rem] text-ink-900/80 leading-loose text-justify flex-1">
               {parseInlineStyles(trimmed.substring(2))}
            </p>
          </div>
        );
      }
      
      return (
        <p key={i} className="mb-4 leading-loose text-justify font-serif text-[1rem] text-ink-900/80 tracking-wide">
          {parseInlineStyles(trimmed)}
        </p>
      );
    });
  };

  if (loading) {
    return (
      <div className="w-full flex flex-col items-center justify-center py-40 opacity-50">
        <Loader2 size={40} className="animate-spin text-ink-900" />
        <p className="mt-4 font-serif text-sm tracking-widest">Loading Chronicles...</p>
      </div>
    );
  }

  if (records.length === 0) {
    return (
      <div className="w-full max-w-4xl mx-auto py-20 px-4 text-center animate-fade-in">
        <div className="w-24 h-24 bg-paper-200 rounded-full flex items-center justify-center mx-auto mb-6">
          <BookOpen className="text-ink-800/20" size={40} />
        </div>
        <h2 className="text-3xl font-serif font-black text-ink-900 mb-4 tracking-widest">手札空空</h2>
        <p className="text-ink-800/40 font-serif italic">“过往皆为序章，且待阁下起卦。”</p>
      </div>
    );
  }

  return (
    <div className="w-full max-w-4xl mx-auto py-12 px-4 animate-fade-in pb-32">
      <div className="flex items-end justify-between mb-12 border-b border-ink-800/10 pb-6">
        <div>
          <h2 className="text-4xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">问道手札</h2>
          <p className="text-sm text-ink-800/40 font-serif tracking-widest uppercase">Journal of Divination</p>
        </div>
        <span className="text-4xl font-serif font-black text-ink-800/10">{records.length}</span>
      </div>

      <div className="space-y-6">
        {records.map((record) => (
          <div key={record.id} className={`group bg-white rounded-sm shadow-sm transition-all border border-ink-800/5 relative overflow-hidden ${expandedId === record.id ? 'shadow-2xl ring-1 ring-ink-800/5' : 'hover:shadow-xl'}`}>
            <div className={`absolute top-0 left-0 w-1 h-full transition-colors ${expandedId === record.id ? 'bg-seal-red' : 'bg-ink-900 group-hover:bg-seal-red'}`}></div>
            
            <div className="p-8 pb-4">
              <div className="flex flex-col md:flex-row justify-between gap-6 mb-6">
                <div className="flex-1">
                  <div className="flex items-center gap-4 mb-2">
                    <span className="text-xs font-serif uppercase tracking-widest text-ink-800/40">{record.dateStr}</span>
                    <span className="px-2 py-0.5 bg-paper-200 text-[10px] rounded-full text-ink-800/60 font-serif">{record.scenario}</span>
                  </div>
                  <h3 className="text-xl font-serif font-bold text-ink-900 leading-relaxed group-hover:text-seal-red transition-colors">
                    {record.question}
                  </h3>
                </div>
                <div className="text-right flex flex-col items-end min-w-[120px]">
                  <span className="text-3xl font-serif font-black text-ink-900 mb-1">{record.hexagramName}</span>
                  {record.alignmentScore && (
                    <span className="text-[10px] text-jade-green font-bold tracking-wider">使命共振 {record.alignmentScore}%</span>
                  )}
                </div>
              </div>

              {/* Summary Section - REMOVED LINE-CLAMP FOR FULL VISIBILITY */}
              <div className="bg-paper-100/50 p-5 rounded-sm border border-ink-800/5 mb-4 relative">
                <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-seal-red/10 to-transparent"></div>
                <div className="flex items-start gap-3">
                  <Feather size={16} className="text-seal-red mt-1 flex-shrink-0" />
                  <div className="flex-1">
                    <span className="text-[10px] font-display font-bold text-ink-800/30 uppercase tracking-[0.2em] block mb-2">Guidance</span>
                    <p className="text-sm font-serif text-ink-800 leading-relaxed italic">
                      {record.interpretationSummary || "暂无摘要，请查看完整解读。"}
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Expanded Section: Note and Details */}
            {expandedId === record.id && (
              <div className="border-t border-ink-800/5 animate-fade-in bg-paper-50/50">
                {/* Full Report Display */}
                <div className="p-8 md:p-12">
                   <div className="flex justify-center mb-8 opacity-30">
                     <div className="w-12 h-1 bg-ink-800/20 rounded-full"></div>
                   </div>
                   
                   <div className="prose max-w-none mb-12">
                      {formatText(record.fullInterpretation)}
                   </div>

                   {/* User Note */}
                   {record.userNote && (
                    <div className="mb-8 bg-yellow-50 p-6 rounded-sm border border-yellow-900/5 shadow-sm">
                      <div className="flex items-center gap-2 mb-3 text-seal-red">
                        <FileText size={16} />
                        <span className="text-[10px] uppercase tracking-widest font-bold">Personal Reflection</span>
                      </div>
                      <p className="font-serif text-ink-900 text-lg leading-relaxed">{record.userNote}</p>
                    </div>
                   )}
                   
                   {/* Actions */}
                   <div className="flex flex-col md:flex-row gap-4 justify-center mt-12 border-t border-ink-800/5 pt-8">
                     {record.pdfUrl && (
                      <a 
                        href={record.pdfUrl} 
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="flex items-center justify-center gap-2 px-6 py-3 bg-ink-900 text-paper-100 hover:bg-seal-red transition-colors text-xs font-serif tracking-widest rounded-sm"
                      >
                        <Download size={14} /> 下载完整报告 (PDF)
                      </a>
                     )}
                     <button onClick={() => handleDelete(record.id)} className="flex items-center justify-center gap-2 px-6 py-3 border border-ink-800/10 hover:border-seal-red text-ink-800/60 hover:text-seal-red transition-colors text-xs font-serif tracking-widest rounded-sm">
                       <Trash2 size={14} /> 永久移除此记录
                     </button>
                   </div>
                </div>
              </div>
            )}

            <div className="flex justify-center p-2 border-t border-ink-800/5 bg-white relative z-10 cursor-pointer hover:bg-paper-50 transition-colors" onClick={() => toggleExpand(record.id)}>
              <button 
                className="flex items-center gap-1.5 text-[10px] font-bold font-display uppercase tracking-[0.2em] text-ink-800/30 hover:text-ink-900 transition-colors py-2"
              >
                {expandedId === record.id ? (
                  <><ChevronUp size={12} /> Fold Report</>
                ) : (
                  <><ChevronDown size={12} /> View Full Report & Journal</>
                )}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default JournalView;
