
import React from 'react';

interface LogoProps {
  className?: string;
  size?: number;
}

const Logo: React.FC<LogoProps> = ({ className = "", size = 40 }) => {
  return (
    <div className={`relative flex items-center justify-center ${className}`} style={{ width: size, height: size }}>
      <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" className="w-full h-full text-ink-900">
        {/* Outer Ring: The Universe / Heaven */}
        <circle cx="50" cy="50" r="46" stroke="currentColor" strokeWidth="1.5" className="opacity-90" />
        
        {/* Inner Ring: Subtle Bagua Suggestion */}
        <circle cx="50" cy="50" r="38" stroke="currentColor" strokeWidth="0.5" strokeDasharray="1 6" className="opacity-50" />
        
        {/* Geometric Pivot: The Decision */}
        <g transform="rotate(45 50 50)">
          {/* Earth Square (Rotated) */}
          <rect x="36" y="36" width="28" height="28" stroke="currentColor" strokeWidth="1" className="opacity-30" />
        </g>

        {/* The Needle / Dao Stroke */}
        <path d="M50 22L53 50L50 78L47 50L50 22Z" fill="#8a1c1c" className="drop-shadow-sm" />
        
        {/* Central Origin */}
        <circle cx="50" cy="50" r="2.5" fill="#fdfbf7" stroke="#8a1c1c" strokeWidth="1.5" />
      </svg>
    </div>
  );
};

export default Logo;
