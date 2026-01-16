import React, { useRef, useState } from 'react';
import html2canvas from 'html2canvas';
import { jsPDF } from 'jspdf';
import { RefreshCcw, Loader2, FileText, Target, Brain, Compass, Save, Check, Feather } from 'lucide-react';
import { UserProfile, LineValue, BaziChart, HistoricalRef, MissionInsight } from '../types';
import { uploadDivinationReport, updateDivinationPdf, updateDivinationNote } from '../services/storageService';
import HexagramView from './HexagramView';
import BaziDisplay from './BaziDisplay';
import Logo from './Logo';

interface ReportViewProps {
  user: UserProfile;
  question: string;
  lines: LineValue[];
  bazi: BaziChart | null;
  interpretation: string | null;
  missionInsight?: MissionInsight | null;
  isLoading: boolean;
  historicalRef?: HistoricalRef | null;
  error?: string | null;
  onReset: () => void;
  onRetry?: () => void;
  recordId?: string; // ID for saving PDF/Note
}

const ReportView: React.FC<ReportViewProps> = ({ 
  user, question, lines, bazi, interpretation, missionInsight, isLoading, historicalRef, error, onReset, onRetry, recordId
}) => {
  const reportRef = useRef<HTMLDivElement>(null);
  const [isGenerating, setIsGenerating] = useState<boolean>(false);
  const [userNote, setUserNote] = useState('');
  const [noteSaving, setNoteSaving] = useState(false);
  const [noteSaved, setNoteSaved] = useState(false);

  const handleDownloadPDF = async () => {
    if (!reportRef.current) return;
    setIsGenerating(true);

    // Save original styles to restore later
    const originalStyles = {
      backgroundColor: reportRef.current.style.backgroundColor,
      backgroundImage: reportRef.current.style.backgroundImage,
      padding: reportRef.current.style.padding,
      boxShadow: reportRef.current.style.boxShadow,
      width: reportRef.current.style.width,
      maxWidth: reportRef.current.style.maxWidth
    };

    // 1. Hide external UI elements
    const stickyHeader = document.querySelector('header');
    const floatActions = document.querySelector('.floating-actions');
    if (stickyHeader) stickyHeader.style.display = 'none';
    if (floatActions) (floatActions as HTMLElement).style.display = 'none';

    // 2. Prepare Report Element for Capture
    // Remove texture, set white background for clarity and compression
    reportRef.current.classList.remove('paper-texture');
    reportRef.current.style.backgroundColor = '#ffffff'; 
    reportRef.current.style.backgroundImage = 'none';
    reportRef.current.style.boxShadow = 'none';
    reportRef.current.style.padding = '30px'; // Moderate padding
    
    // Fix width to ensure consistent layout during capture (prevent text reflow issues)
    reportRef.current.style.width = '1200px'; 
    reportRef.current.style.maxWidth = '1200px';
    reportRef.current.style.margin = '0 auto';

    // 3. Handle Sticky Elements & PDF-Specific Visibility
    const stickyElements = document.querySelectorAll('.sticky');
    stickyElements.forEach(el => {
      (el as HTMLElement).classList.remove('sticky');
      (el as HTMLElement).style.position = 'static';
    });

    // Show the PDF Journal Display Module (hidden by default on screen)
    const journalDisplay = reportRef.current.querySelector('.pdf-journal-display') as HTMLElement;
    if (journalDisplay) journalDisplay.style.display = 'block';

    // Disable animations
    const animatedElements = reportRef.current.querySelectorAll('*');
    animatedElements.forEach(el => {
      (el as HTMLElement).style.animation = 'none';
      (el as HTMLElement).style.transition = 'none';
    });

    try {
      const canvas = await html2canvas(reportRef.current, { 
        backgroundColor: '#ffffff',
        scale: 1.5, // 1.5 is good balance. 2.0 is too big for long reports.
        useCORS: true,
        logging: false,
        allowTaint: true,
        imageTimeout: 15000,
        ignoreElements: (element) => element.classList.contains('no-print')
      });
      
      // Use moderate JPEG compression (0.7) to keep text readable but file small
      const imgData = canvas.toDataURL('image/jpeg', 0.7);
      
      // A4-ish ratio calculation, or just fit content
      const imgWidth = canvas.width;
      const imgHeight = canvas.height;
      
      // Create PDF matching the image dimensions
      const pdf = new jsPDF({ 
        orientation: imgWidth > imgHeight ? 'landscape' : 'portrait', 
        unit: 'px', 
        format: [imgWidth * 0.75, imgHeight * 0.75], 
        compress: true 
      });
      
      pdf.addImage(imgData, 'JPEG', 0, 0, imgWidth * 0.75, imgHeight * 0.75, undefined, 'FAST');
      
      const fileName = `DaoDecision_${user.name || 'User'}_${new Date().toISOString().slice(0,10)}.pdf`;
      pdf.save(fileName);

      // 4. Upload to Supabase Storage
      if (recordId) {
        const blob = pdf.output('blob');
        const publicUrl = await uploadDivinationReport(blob, recordId);
        if (publicUrl) {
          await updateDivinationPdf(recordId, publicUrl);
        }
      }

    } catch (err) {
      console.error("PDF Generation Error:", err);
      alert("生成 PDF 遇到问题，请重试");
    } finally {
      // 5. Restore UI
      reportRef.current.classList.add('paper-texture');
      reportRef.current.style.backgroundColor = originalStyles.backgroundColor;
      reportRef.current.style.backgroundImage = originalStyles.backgroundImage;
      reportRef.current.style.padding = originalStyles.padding;
      reportRef.current.style.boxShadow = originalStyles.boxShadow;
      reportRef.current.style.width = originalStyles.width;
      reportRef.current.style.maxWidth = originalStyles.maxWidth;
      reportRef.current.style.margin = '';

      if (stickyHeader) stickyHeader.style.display = '';
      if (floatActions) (floatActions as HTMLElement).style.display = '';
      
      // Restore sticky
      stickyElements.forEach(el => {
        (el as HTMLElement).classList.add('sticky');
        (el as HTMLElement).style.position = '';
      });

      // Hide PDF Journal Display again
      if (journalDisplay) journalDisplay.style.display = 'none';

      // Restore animations
      animatedElements.forEach(el => {
         (el as HTMLElement).style.animation = '';
         (el as HTMLElement).style.transition = '';
      });

      setIsGenerating(false);
    }
  };

  const handleSaveNote = async () => {
    if (!recordId || !userNote.trim()) return;
    setNoteSaving(true);
    await updateDivinationNote(recordId, userNote);
    setNoteSaving(false);
    setNoteSaved(true);
    setTimeout(() => setNoteSaved(false), 2000);
  };

  const formatText = (text: string) => {
    if (!text) return null;
    return text.split('\n').map((line, i) => {
      const trimmed = line.trim();
      if (!trimmed) return <div key={i} className="h-6" />;
      
      if (trimmed.startsWith('# ')) {
        const title = trimmed.replace('# ', '');
        return (
          <div key={i} className="mt-20 mb-10 group break-before-page">
             <span className="block font-display text-xs font-bold text-seal-red tracking-[0.4em] uppercase mb-3 opacity-0 group-hover:opacity-100 transition-opacity duration-700">Chapter Analysis</span>
             <h2 className="font-serif font-black text-3xl md:text-4xl text-ink-900 leading-tight relative inline-block">
               {title}
               <span className="absolute -bottom-2 left-0 w-1/3 h-1 bg-mystic-gold/40"></span>
             </h2>
          </div>
        );
      }
      
      if (trimmed.startsWith('## ')) {
        return (
          <h3 key={i} className="font-serif font-bold text-2xl mt-12 mb-6 text-ink-800 flex items-center gap-4">
            <span className="w-8 h-px bg-ink-800/20"></span>
            {trimmed.replace('## ', '')}
          </h3>
        );
      }
      
      if (trimmed.startsWith('>')) {
        return (
          <blockquote key={i} className="relative p-8 my-10 bg-paper-200/50 border border-ink-800/5 rounded-sm">
             <span className="absolute top-4 left-4 text-6xl font-serif text-mystic-gold/20 leading-none">“</span>
             <p className="font-serif italic text-lg text-ink-800/80 relative z-10 leading-relaxed pl-6">
               {trimmed.replace('>', '').trim()}
             </p>
          </blockquote>
        );
      }
      
      return (
        <p key={i} className="mb-6 leading-[2.2] text-justify font-serif text-[1.1rem] text-ink-900/90 tracking-wide">
          {trimmed.split(/(\*\*.*?\*\*)/).map((part, index) => 
            part.startsWith('**') && part.endsWith('**') ? (
              <span key={index} className="font-bold text-seal-red/90 border-b border-seal-red/20 pb-0.5 mx-1">
                {part.slice(2, -2)}
              </span>
            ) : part
          )}
        </p>
      );
    });
  };

  return (
    <div className="w-full max-w-5xl mx-auto pb-20 sm:pb-40 animate-fade-in-up px-3 sm:px-4 md:px-0">
      {/* Floating Action Bar - 移动端改为底部固定 */}
      <div className="floating-actions flex justify-between items-center mb-8 sm:mb-16 sticky sm:relative top-auto sm:top-28 bottom-0 sm:bottom-auto left-0 right-0 sm:left-auto sm:right-auto z-40 bg-white/90 sm:bg-white/70 backdrop-blur-xl py-3 px-4 sm:py-4 sm:px-8 rounded-t-2xl sm:rounded-full border border-ink-800/5 shadow-glass mx-auto max-w-full sm:max-w-2xl transition-all hover:shadow-float">
        <button onClick={onReset} className="flex items-center gap-1.5 sm:gap-2 text-ink-800/50 hover:text-seal-red transition-all group">
          <RefreshCcw size={14} className="sm:w-4 sm:h-4 group-hover:-rotate-180 transition-transform duration-500" />
          <span className="font-display text-[9px] sm:text-[10px] font-bold tracking-[0.15em] sm:tracking-[0.2em] uppercase">再问一卦</span>
        </button>
        <div className="w-px h-3 sm:h-4 bg-ink-800/10"></div>
        <button onClick={handleDownloadPDF} disabled={isGenerating || isLoading} className="flex items-center gap-1.5 sm:gap-2 text-ink-900 hover:text-seal-red transition-all disabled:opacity-30">
          <span className="font-display text-[9px] sm:text-[10px] font-bold tracking-[0.15em] sm:tracking-[0.2em] uppercase">结缘留存</span>
          {isGenerating ? <Loader2 size={14} className="sm:w-4 sm:h-4 animate-spin" /> : <FileText size={14} className="sm:w-4 sm:h-4" />}
        </button>
      </div>

      <div ref={reportRef} className="bg-paper-100 p-4 sm:p-8 md:p-20 shadow-2xl relative rounded-sm paper-texture min-h-screen">
        {/* Decorative Watermark - hidden via CSS class in JS during print */}
        <div className="absolute top-0 right-0 p-20 opacity-[0.02] pointer-events-none no-print">
          <Logo size={400} />
        </div>

        {/* Mission Dashboard */}
        {!isLoading && missionInsight && (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4 sm:gap-6 mb-16 sm:mb-24 animate-fade-in relative z-10">
            {[
              { label: 'Mission Alignment', score: `${missionInsight.alignmentScore}%`, icon: <Compass size={20} className="sm:w-6 sm:h-6" />, color: 'text-seal-red' },
              { label: 'Life Archetype', score: missionInsight.primaryArchetype, icon: <Brain size={20} className="sm:w-6 sm:h-6" />, color: 'text-jade-green' },
              { label: 'Current Lesson', score: missionInsight.spiritualLesson, icon: <Target size={20} className="sm:w-6 sm:h-6" />, color: 'text-mystic-gold', isText: true }
            ].map((item, idx) => (
              <div key={idx} className="bg-white/60 backdrop-blur-sm p-5 sm:p-8 rounded-sm border border-ink-800/5 flex flex-col items-center text-center hover:shadow-glass transition-shadow">
                <div className={`${item.color} mb-3 sm:mb-4 opacity-80`}>{item.icon}</div>
                <span className="font-display text-[8px] sm:text-[9px] font-bold text-ink-800/30 tracking-[0.2em] sm:tracking-[0.3em] uppercase mb-2 sm:mb-3">{item.label}</span>
                <div className={`font-serif font-black text-ink-900 ${item.isText ? 'text-xs sm:text-sm leading-relaxed' : 'text-2xl sm:text-3xl'}`}>
                  {item.score}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Report Header */}
        <div className="text-center mb-16 sm:mb-32 relative z-10">
          <div className="flex justify-center mb-4 sm:mb-8">
             <div className="px-4 sm:px-6 py-1.5 sm:py-2 border border-ink-800/10 rounded-full bg-white/50 backdrop-blur-sm">
                <span className="font-display text-[8px] sm:text-[10px] font-bold tracking-[0.3em] sm:tracking-[0.4em] text-ink-800/50 uppercase">天 机 判 词</span>
             </div>
          </div>
          <h1 className="text-3xl sm:text-5xl md:text-6xl lg:text-7xl font-serif font-black text-ink-900 tracking-[0.15em] sm:tracking-[0.2em] leading-tight mb-4 sm:mb-8">天 道 启 示</h1>
          <div className="w-16 sm:w-24 h-0.5 sm:h-1 bg-gradient-to-r from-transparent via-seal-red to-transparent mx-auto opacity-30 mb-4 sm:mb-8"></div>
          <p className="font-serif italic text-ink-800/40 tracking-widest text-sm sm:text-xl">"指点迷津，顺势而为"</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-[1fr_360px] gap-8 sm:gap-20 mb-16 sm:mb-32 relative z-10">
          {/* Main Content */}
          <div>
            <div className="mb-8 sm:mb-16">
               <span className="font-display text-[9px] sm:text-xs font-bold text-seal-red tracking-[0.3em] sm:tracking-[0.4em] uppercase block mb-3 sm:mb-4">叩 问</span>
               <h2 className="text-xl sm:text-2xl md:text-3xl lg:text-4xl font-serif font-bold text-ink-900 leading-normal border-l-2 sm:border-l-4 border-ink-900 pl-4 sm:pl-8 italic">
                 “{question}”
               </h2>
            </div>
            
            <div className="prose max-w-none">
              {isLoading ? (
                <div className="flex flex-col items-center justify-center py-32 space-y-8 opacity-60">
                  <Logo size={60} className="animate-spin-slow text-ink-200" />
                  <p className="font-display text-xs font-bold animate-pulse tracking-[0.4em] uppercase text-ink-900">Decoding Celestial Patterns...</p>
                </div>
              ) : error ? (
                <div className="bg-seal-red/5 p-12 text-center border border-seal-red/10">
                  <p className="text-seal-red text-lg font-serif mb-6">{error}</p>
                  <button onClick={onRetry} className="underline font-display text-xs font-bold uppercase tracking-widest text-ink-800">Retry Connection</button>
                </div>
              ) : (
                <div className="markdown-report animate-fade-in">
                  {formatText(interpretation || '')}
                </div>
              )}
            </div>
          </div>

          {/* Sidebar Data Visualization */}
          <div className="space-y-12">
            {/* Note: 'sticky' class removed dynamically during PDF generation */}
            <div className="sticky top-40 space-y-12">
              <div className="bg-white/80 p-8 rounded-sm shadow-sm border border-ink-800/5 break-inside-avoid">
                <div className="text-center mb-8 border-b border-ink-800/5 pb-4">
                   <span className="font-display text-[9px] font-bold tracking-[0.3em] text-ink-800/30 uppercase block mb-2">Hexagram Energy</span>
                   <div className="text-3xl font-serif font-black text-ink-900">{historicalRef?.hexagramName}</div>
                </div>
                <HexagramView lines={lines} isAnimated={false} />
              </div>
              
              {bazi && (
                <div className="relative break-inside-avoid">
                  <div className="absolute -inset-4 bg-paper-200/50 rounded-sm -z-10 rotate-2"></div>
                  <BaziDisplay bazi={bazi} />
                </div>
              )}
            </div>
          </div>
        </div>

        {/* PDF Only: Journal Display Module (Initially Hidden) */}
        {/* This block replaces the editable text area in the generated PDF */}
        {userNote && (
          <div className="pdf-journal-display hidden mt-20 mb-10 break-inside-avoid">
             <div className="relative p-12 bg-paper-200/30 border-y border-ink-800/10">
                <div className="absolute top-0 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-white px-6 py-1 border border-ink-800/5 rounded-full shadow-sm">
                  <span className="font-display text-[10px] font-bold text-seal-red tracking-[0.3em] uppercase flex items-center gap-2">
                    <Feather size={12} /> Personal Reflection
                  </span>
                </div>
                <h3 className="text-center font-serif font-bold text-3xl text-ink-900 mb-8 tracking-widest">问卦手札</h3>
                <div className="max-w-3xl mx-auto">
                  <p className="font-serif text-lg leading-loose text-ink-800/90 whitespace-pre-wrap text-justify italic">
                    {userNote}
                  </p>
                </div>
                <div className="flex justify-center mt-8">
                   <div className="w-12 h-1 bg-ink-800/10 rounded-full"></div>
                </div>
             </div>
          </div>
        )}

        {/* Screen Only: Personal Diary Editor */}
        {!isLoading && !error && recordId && (
          <div className="mt-32 pt-16 border-t border-ink-800/10 no-print">
            <div className="max-w-3xl mx-auto">
              <div className="flex items-center gap-3 mb-6">
                <FileText size={20} className="text-seal-red" />
                <h3 className="text-2xl font-serif font-black text-ink-900">问卦日记</h3>
              </div>
              <div className="bg-white/50 p-6 rounded-sm border border-ink-800/10">
                <textarea 
                  value={userNote}
                  onChange={(e) => setUserNote(e.target.value)}
                  placeholder="记录此刻的心境、感悟或后续的行动计划..."
                  className="w-full h-32 bg-transparent font-serif text-lg outline-none resize-none placeholder:text-ink-800/20"
                />
                <div className="flex justify-end mt-4">
                  <button 
                    onClick={handleSaveNote}
                    disabled={noteSaving}
                    className="flex items-center gap-2 px-6 py-2 bg-ink-900 text-paper-100 font-serif text-sm tracking-widest hover:bg-seal-red transition-colors disabled:opacity-50"
                  >
                    {noteSaving ? <Loader2 size={14} className="animate-spin"/> : noteSaved ? <Check size={14} /> : <Save size={14} />}
                    {noteSaved ? '已保存' : '保存日记'}
                  </button>
                </div>
              </div>
              <p className="text-[10px] text-ink-800/40 mt-4 text-center font-serif">
                * 日记内容将保存在“问道手札”中，仅您自己可见。PDF 导出时将包含此内容。
              </p>
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="mt-32 pt-16 border-t border-ink-800/5 text-center flex flex-col items-center gap-6 opacity-40 hover:opacity-100 transition-opacity">
          <Logo size={32} />
          <div className="font-display text-[10px] font-bold tracking-[0.5em] text-ink-900 uppercase">Dao Decision Engine</div>
        </div>
      </div>
    </div>
  );
};

export default ReportView;