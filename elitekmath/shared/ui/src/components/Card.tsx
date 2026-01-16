import React from 'react';

export interface CardProps {
  children: React.ReactNode;
  title?: string;
  subtitle?: string;
  footer?: React.ReactNode;
  className?: string;
  headerAction?: React.ReactNode;
  onClick?: () => void;
  variant?: 'default' | 'elevated' | 'flat';
  hoverable?: boolean;
}

export const Card: React.FC<CardProps> = ({
  children,
  title,
  subtitle,
  footer,
  className = '',
  headerAction,
  onClick,
  variant = 'default',
  hoverable = true,
}) => {
  const variants = {
    default: `
      bg-white border-2 border-elite-border-light
      ${hoverable || onClick ? 'hover:border-[#4285F4]/40 hover:shadow-elite-lg hover:scale-[1.01]' : ''}
      shadow-elite-md
    `.trim().replace(/\s+/g, ' '),

    elevated: `
      bg-white border-2 border-transparent
      ${hoverable || onClick ? 'hover:shadow-elite-2xl hover:-translate-y-1 hover:scale-[1.02]' : ''}
      shadow-elite-xl
    `.trim().replace(/\s+/g, ' '),

    flat: `
      bg-elite-bg-secondary border-2 border-transparent
      ${hoverable || onClick ? 'hover:bg-white hover:shadow-elite-md hover:border-elite-border-light hover:scale-[1.01]' : ''}
      shadow-none
    `.trim().replace(/\s+/g, ' '),
  };

  return (
    <div
      className={`
        rounded-2xl overflow-hidden transition-all duration-300 ease-out group
        ${variants[variant]}
        ${onClick ? 'cursor-pointer active:scale-[0.99]' : ''}
        ${className}
      `.trim().replace(/\s+/g, ' ')}
      onClick={onClick}
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
      onKeyDown={onClick ? (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onClick();
        }
      } : undefined}
    >
      {(title || subtitle || headerAction) && (
        <div className="px-6 py-4 border-b border-elite-border-light flex justify-between items-start bg-white">
          <div>
            {title && (
              <h3 className="text-xl font-bold text-elite-text-primary tracking-tight">
                {title}
              </h3>
            )}
            {subtitle && (
              <p className="text-sm text-elite-text-secondary mt-1">
                {subtitle}
              </p>
            )}
          </div>
          {headerAction && <div>{headerAction}</div>}
        </div>
      )}

      <div className="p-6">{children}</div>

      {footer && (
        <div className="px-6 py-4 border-t border-elite-border-light bg-elite-bg-secondary">
          {footer}
        </div>
      )}
    </div>
  );
};
