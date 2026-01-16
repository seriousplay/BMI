import React from 'react';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'accent' | 'secondary' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  fullWidth?: boolean;
  loading?: boolean;
}

export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  size = 'md',
  fullWidth = false,
  loading = false,
  className = '',
  disabled,
  ...props
}) => {
  const baseStyles = `
    inline-flex items-center justify-center
    font-semibold rounded-xl
    transition-all duration-200 ease-out
    active:scale-[0.97]
    disabled:opacity-50 disabled:cursor-not-allowed
    focus:outline-none focus:ring-2 focus:ring-offset-2
    transform
  `.trim().replace(/\s+/g, ' ');

  const variants = {
    primary: `
      bg-elite-primary text-white
      hover:bg-[#0d2f52] active:bg-[#081b32]
      shadow-elite-sm hover:shadow-elite-md hover:-translate-y-0.5
      focus:ring-elite-primary/30
    `.trim().replace(/\s+/g, ' '),

    accent: `
      bg-elite-accent text-elite-primary
      hover:bg-[#e6c200] active:bg-[#ccad00]
      shadow-elite-sm hover:shadow-elite-md hover:-translate-y-0.5
      focus:ring-elite-accent/30
    `.trim().replace(/\s+/g, ' '),

    secondary: `
      bg-elite-bg-secondary text-elite-text-primary border-2 border-elite-border-light
      hover:bg-elite-bg-tertiary hover:border-elite-border-medium hover:shadow-elite-sm
      active:bg-[#dee2e6]
      focus:ring-elite-blue/20
    `.trim().replace(/\s+/g, ' '),

    ghost: `
      bg-transparent text-elite-text-primary
      hover:bg-elite-bg-secondary hover:shadow-elite-sm
      active:bg-elite-bg-tertiary
      focus:ring-elite-blue/20
    `.trim().replace(/\s+/g, ' '),

    danger: `
      bg-elite-error text-white
      hover:bg-[#d93025] active:bg-[#c5221f]
      shadow-elite-sm hover:shadow-elite-md hover:-translate-y-0.5
      focus:ring-elite-error/30
    `.trim().replace(/\s+/g, ' '),
  };

  const sizes = {
    sm: 'h-8 px-4 text-xs gap-1.5',
    md: 'h-11 px-6 text-sm gap-2',
    lg: 'h-14 px-8 text-base gap-2.5',
  };

  return (
    <button
      className={`
        ${baseStyles}
        ${variants[variant]}
        ${sizes[size]}
        ${fullWidth ? 'w-full' : ''}
        ${className}
      `.trim().replace(/\s+/g, ' ')}
      disabled={disabled || loading}
      {...props}
    >
      {loading && (
        <svg className="animate-spin h-4 w-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      )}
      {children}
    </button>
  );
};
