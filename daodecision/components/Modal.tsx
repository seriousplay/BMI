import React, { useEffect } from 'react';
import { X, AlertTriangle, CheckCircle, Info, AlertCircle } from 'lucide-react';

export type ModalType = 'success' | 'error' | 'warning' | 'info';

export interface AlertModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  message: string;
  type?: ModalType;
  showIcon?: boolean;
  autoClose?: boolean;
  autoCloseDelay?: number;
}

export const AlertModal: React.FC<AlertModalProps> = ({
  isOpen,
  onClose,
  title,
  message,
  type = 'info',
  showIcon = true,
  autoClose = false,
  autoCloseDelay = 3000
}) => {
  useEffect(() => {
    if (autoClose && isOpen) {
      const timer = setTimeout(() => {
        onClose();
      }, autoCloseDelay);
      return () => clearTimeout(timer);
    }
  }, [autoClose, isOpen, autoCloseDelay, onClose]);

  if (!isOpen) return null;

  const iconConfig = {
    success: { icon: CheckCircle, color: 'text-jade-green', bgColor: 'bg-jade-green/10' },
    error: { icon: AlertCircle, color: 'text-seal-red', bgColor: 'bg-seal-red/10' },
    warning: { icon: AlertTriangle, color: 'text-amber-600', bgColor: 'bg-amber-100' },
    info: { icon: Info, color: 'text-blue-600', bgColor: 'bg-blue-100' }
  };

  const Icon = iconConfig[type].icon;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 animate-fade-in">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-black/50 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Modal */}
      <div className="relative bg-white rounded-sm shadow-2xl max-w-md w-full animate-slide-up">
        {/* Header */}
        <div className="flex items-start justify-between p-6 border-b border-ink-800/10">
          <div className="flex items-start gap-3 flex-1">
            {showIcon && (
              <div className={`p-2 rounded-sm ${iconConfig[type].bgColor} flex-shrink-0`}>
                <Icon size={24} className={iconConfig[type].color} />
              </div>
            )}
            <div className="flex-1">
              {title && (
                <h3 className="text-lg font-serif font-bold text-ink-900 mb-1">
                  {title}
                </h3>
              )}
              <p className="text-sm text-ink-800/70 font-serif leading-relaxed">
                {message}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="ml-4 text-ink-800/40 hover:text-seal-red transition-colors flex-shrink-0"
          >
            <X size={20} />
          </button>
        </div>

        {/* Footer */}
        <div className="p-6 flex justify-end">
          <button
            onClick={onClose}
            className="px-6 py-2 bg-seal-red text-paper-100 font-serif font-bold tracking-wider hover:bg-seal-red-light transition-colors shadow-sm"
          >
            确定
          </button>
        </div>
      </div>
    </div>
  );
};

export interface ConfirmModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void;
  title: string;
  message: string;
  confirmText?: string;
  cancelText?: string;
  type?: ModalType;
  showIcon?: boolean;
}

export const ConfirmModal: React.FC<ConfirmModalProps> = ({
  isOpen,
  onClose,
  onConfirm,
  title,
  message,
  confirmText = '确定',
  cancelText = '取消',
  type = 'warning',
  showIcon = true
}) => {
  if (!isOpen) return null;

  const iconConfig = {
    success: { icon: CheckCircle, color: 'text-jade-green', bgColor: 'bg-jade-green/10' },
    error: { icon: AlertCircle, color: 'text-seal-red', bgColor: 'bg-seal-red/10' },
    warning: { icon: AlertTriangle, color: 'text-amber-600', bgColor: 'bg-amber-100' },
    info: { icon: Info, color: 'text-blue-600', bgColor: 'bg-blue-100' }
  };

  const Icon = iconConfig[type].icon;

  const handleConfirm = () => {
    onConfirm();
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 animate-fade-in">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-black/50 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Modal */}
      <div className="relative bg-white rounded-sm shadow-2xl max-w-md w-full animate-slide-up">
        {/* Header */}
        <div className="flex items-start justify-between p-6 border-b border-ink-800/10">
          <div className="flex items-start gap-3 flex-1">
            {showIcon && (
              <div className={`p-2 rounded-sm ${iconConfig[type].bgColor} flex-shrink-0`}>
                <Icon size={24} className={iconConfig[type].color} />
              </div>
            )}
            <div className="flex-1">
              <h3 className="text-lg font-serif font-bold text-ink-900 mb-1">
                {title}
              </h3>
              <p className="text-sm text-ink-800/70 font-serif leading-relaxed">
                {message}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="ml-4 text-ink-800/40 hover:text-seal-red transition-colors flex-shrink-0"
          >
            <X size={20} />
          </button>
        </div>

        {/* Footer */}
        <div className="p-6 flex justify-end gap-3">
          <button
            onClick={onClose}
            className="px-6 py-2 border-2 border-ink-900/10 text-ink-900 font-serif font-bold tracking-wider hover:border-mystic-gold hover:text-mystic-gold transition-colors"
          >
            {cancelText}
          </button>
          <button
            onClick={handleConfirm}
            className="px-6 py-2 bg-seal-red text-paper-100 font-serif font-bold tracking-wider hover:bg-seal-red-light transition-colors shadow-sm"
          >
            {confirmText}
          </button>
        </div>
      </div>
    </div>
  );
};

// Hook for easy usage
export const useAlert = () => {
  const [state, setState] = React.useState<{
    isOpen: boolean;
    title?: string;
    message: string;
    type: ModalType;
  }>({
    isOpen: false,
    message: '',
    type: 'info'
  });

  const showAlert = (message: string, options?: {
    title?: string;
    type?: ModalType;
  }) => {
    setState({
      isOpen: true,
      message,
      title: options?.title,
      type: options?.type || 'info'
    });
  };

  const closeAlert = () => {
    setState(prev => ({ ...prev, isOpen: false }));
  };

  return {
    alert: showAlert,
    closeAlert,
    AlertComponent: (
      <AlertModal
        isOpen={state.isOpen}
        onClose={closeAlert}
        title={state.title}
        message={state.message}
        type={state.type}
      />
    )
  };
};

// Hook for confirm dialogs
export const useConfirm = () => {
  const [state, setState] = React.useState<{
    isOpen: boolean;
    title: string;
    message: string;
    onConfirm: () => void;
    confirmText?: string;
    cancelText?: string;
    type?: ModalType;
  }>({
    isOpen: false,
    title: '',
    message: '',
    onConfirm: () => {},
    type: 'warning'
  });

  const confirm = (
    title: string,
    message: string,
    onConfirm: () => void,
    options?: {
      confirmText?: string;
      cancelText?: string;
      type?: ModalType;
    }
  ) => {
    setState({
      isOpen: true,
      title,
      message,
      onConfirm,
      confirmText: options?.confirmText,
      cancelText: options?.cancelText,
      type: options?.type || 'warning'
    });
  };

  const closeConfirm = () => {
    setState(prev => ({ ...prev, isOpen: false }));
  };

  return {
    confirm,
    closeConfirm,
    ConfirmComponent: (
      <ConfirmModal
        isOpen={state.isOpen}
        onClose={closeConfirm}
        onConfirm={state.onConfirm}
        title={state.title}
        message={state.message}
        confirmText={state.confirmText}
        cancelText={state.cancelText}
        type={state.type}
      />
    )
  };
};

export default AlertModal;
