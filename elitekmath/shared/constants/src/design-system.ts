/**
 * EliteKmath Design System
 * 基于 front-prototype 的现代化设计系统
 */

export const COLORS = {
  // Primary Colors
  primary: '#0A2540',      // 深海蓝 - 主品牌色
  accent: '#FFD700',       // 金色 - 强调色

  // Semantic Colors
  techBlue: '#4285F4',     // 科技蓝
  success: '#34A853',      // 成功绿
  error: '#EA4335',        // 错误红
  warning: '#FBBC04',      // 警告黄
  info: '#4285F4',         // 信息蓝

  // Neutral Colors
  bg: {
    primary: '#FFFFFF',
    secondary: '#F8F9FA',
    tertiary: '#E9ECEF',
  },

  text: {
    primary: '#0A2540',
    secondary: '#6C757D',
    tertiary: '#ADB5BD',
    inverse: '#FFFFFF',
  },

  border: {
    light: '#E9ECEF',
    medium: '#DEE2E6',
    dark: '#CED4DA',
  },
} as const;

export const TYPOGRAPHY = {
  fontFamily: {
    base: "'Inter', system-ui, -apple-system, sans-serif",
    mono: "'Fira Code', 'Courier New', monospace",
  },

  fontSize: {
    xs: '0.75rem',      // 12px
    sm: '0.875rem',     // 14px
    base: '1rem',       // 16px
    lg: '1.125rem',     // 18px
    xl: '1.25rem',      // 20px
    '2xl': '1.5rem',    // 24px
    '3xl': '1.875rem',  // 30px
    '4xl': '2.25rem',   // 36px
    '5xl': '3rem',      // 48px
    '6xl': '3.75rem',   // 60px
    '7xl': '4.5rem',    // 72px
  },

  fontWeight: {
    normal: 400,
    medium: 500,
    semibold: 600,
    bold: 700,
    black: 900,
  },

  lineHeight: {
    tight: 1.1,
    normal: 1.5,
    relaxed: 1.75,
  },

  letterSpacing: {
    tight: '-0.025em',
    normal: '0',
    wide: '0.025em',
    wider: '0.05em',
  },
} as const;

export const SPACING = {
  0: '0',
  1: '0.25rem',   // 4px
  2: '0.5rem',    // 8px
  3: '0.75rem',   // 12px
  4: '1rem',      // 16px
  5: '1.25rem',   // 20px
  6: '1.5rem',    // 24px
  8: '2rem',      // 32px
  10: '2.5rem',   // 40px
  12: '3rem',     // 48px
  16: '4rem',     // 64px
  20: '5rem',     // 80px
  24: '6rem',     // 96px
} as const;

export const BORDER_RADIUS = {
  none: '0',
  sm: '0.375rem',   // 6px
  md: '0.5rem',     // 8px
  lg: '0.75rem',    // 12px
  xl: '1rem',       // 16px
  '2xl': '1.5rem',  // 24px
  '3xl': '2rem',    // 32px
  full: '9999px',
} as const;

export const SHADOWS = {
  none: 'none',
  sm: '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
  md: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
  lg: '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
  xl: '0 20px 25px -5px rgba(0, 0, 0, 0.1)',
  '2xl': '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
  inner: 'inset 0 2px 4px 0 rgba(0, 0, 0, 0.06)',
} as const;

export const TRANSITIONS = {
  fast: '150ms cubic-bezier(0.4, 0, 0.2, 1)',
  normal: '300ms cubic-bezier(0.4, 0, 0.2, 1)',
  slow: '500ms cubic-bezier(0.4, 0, 0.2, 1)',
} as const;

export const Z_INDEX = {
  dropdown: 1000,
  sticky: 1020,
  fixed: 1030,
  modalBackdrop: 1040,
  modal: 1050,
  popover: 1060,
  tooltip: 1070,
} as const;

export const BREAKPOINTS = {
  sm: '640px',
  md: '768px',
  lg: '1024px',
  xl: '1280px',
  '2xl': '1536px',
} as const;

// Component-specific constants
export const BUTTON_VARIANTS = {
  primary: {
    bg: COLORS.primary,
    text: COLORS.text.inverse,
    hoverBg: '#0d2f52',
    activeBg: '#081b32',
  },
  accent: {
    bg: COLORS.accent,
    text: COLORS.primary,
    hoverBg: '#e6c200',
    activeBg: '#ccad00',
  },
  secondary: {
    bg: COLORS.bg.secondary,
    text: COLORS.text.primary,
    hoverBg: COLORS.bg.tertiary,
    activeBg: '#dee2e6',
  },
  ghost: {
    bg: 'transparent',
    text: COLORS.text.primary,
    hoverBg: COLORS.bg.secondary,
    activeBg: COLORS.bg.tertiary,
  },
  danger: {
    bg: COLORS.error,
    text: COLORS.text.inverse,
    hoverBg: '#d93025',
    activeBg: '#c5221f',
  },
} as const;

export const CARD_STYLES = {
  default: {
    bg: COLORS.bg.primary,
    border: COLORS.border.light,
    shadow: SHADOWS.md,
    hoverShadow: SHADOWS.lg,
    radius: BORDER_RADIUS['2xl'],
  },
  elevated: {
    bg: COLORS.bg.primary,
    border: 'transparent',
    shadow: SHADOWS.xl,
    hoverShadow: SHADOWS['2xl'],
    radius: BORDER_RADIUS['3xl'],
  },
  flat: {
    bg: COLORS.bg.secondary,
    border: 'transparent',
    shadow: SHADOWS.none,
    hoverShadow: SHADOWS.sm,
    radius: BORDER_RADIUS.xl,
  },
} as const;

// Animation keyframes
export const ANIMATIONS = {
  fadeIn: 'fadeIn 0.3s ease-in-out',
  slideUp: 'slideUp 0.3s ease-out',
  slideDown: 'slideDown 0.3s ease-out',
  scaleIn: 'scaleIn 0.2s ease-out',
  spin: 'spin 1s linear infinite',
  pulse: 'pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
} as const;

// Gradient presets
export const GRADIENTS = {
  primary: `linear-gradient(135deg, ${COLORS.primary} 0%, #0d2f52 100%)`,
  accent: `linear-gradient(135deg, ${COLORS.accent} 0%, #e6c200 100%)`,
  techBlue: `linear-gradient(135deg, ${COLORS.techBlue} 0%, #1a73e8 100%)`,
  success: `linear-gradient(135deg, ${COLORS.success} 0%, #2d9348 100%)`,
  sunset: `linear-gradient(135deg, ${COLORS.accent} 0%, ${COLORS.techBlue} 100%)`,
  ocean: `linear-gradient(135deg, ${COLORS.primary} 0%, ${COLORS.techBlue} 100%)`,
} as const;

// Export all as a single design system object
export const DESIGN_SYSTEM = {
  colors: COLORS,
  typography: TYPOGRAPHY,
  spacing: SPACING,
  borderRadius: BORDER_RADIUS,
  shadows: SHADOWS,
  transitions: TRANSITIONS,
  zIndex: Z_INDEX,
  breakpoints: BREAKPOINTS,
  buttonVariants: BUTTON_VARIANTS,
  cardStyles: CARD_STYLES,
  animations: ANIMATIONS,
  gradients: GRADIENTS,
} as const;

export default DESIGN_SYSTEM;
