import React, { createContext, useContext, useState, ReactNode } from 'react';
import { AlertModal, ConfirmModal, ModalType } from '../components/Modal';

interface AlertOptions {
  title?: string;
  type?: ModalType;
}

interface ConfirmOptions {
  title: string;
  message: string;
  confirmText?: string;
  cancelText?: string;
  type?: ModalType;
}

interface ModalContextType {
  alert: (message: string, options?: AlertOptions) => void;
  confirm: (title: string, message: string, onConfirm: () => void, options?: Omit<ConfirmOptions, 'title' | 'message'>) => void;
}

const ModalContext = createContext<ModalContextType | undefined>(undefined);

export const ModalProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [alertState, setAlertState] = useState<{
    isOpen: boolean;
    title?: string;
    message: string;
    type: ModalType;
  }>({
    isOpen: false,
    message: '',
    type: 'info'
  });

  const [confirmState, setConfirmState] = useState<{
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

  const alert = (message: string, options?: AlertOptions) => {
    setAlertState({
      isOpen: true,
      message,
      title: options?.title,
      type: options?.type || 'info'
    });
  };

  const confirm = (
    title: string,
    message: string,
    onConfirm: () => void,
    options?: Omit<ConfirmOptions, 'title' | 'message'>
  ) => {
    setConfirmState({
      isOpen: true,
      title,
      message,
      onConfirm,
      confirmText: options?.confirmText,
      cancelText: options?.cancelText,
      type: options?.type || 'warning'
    });
  };

  const handleAlertClose = () => {
    setAlertState(prev => ({ ...prev, isOpen: false }));
  };

  const handleConfirmClose = () => {
    setConfirmState(prev => ({ ...prev, isOpen: false }));
  };

  const handleConfirmAction = () => {
    confirmState.onConfirm();
    handleConfirmClose();
  };

  return (
    <ModalContext.Provider value={{ alert, confirm }}>
      {children}
      
      {/* Alert Modal */}
      <AlertModal
        isOpen={alertState.isOpen}
        onClose={handleAlertClose}
        title={alertState.title}
        message={alertState.message}
        type={alertState.type}
      />

      {/* Confirm Modal */}
      <ConfirmModal
        isOpen={confirmState.isOpen}
        onClose={handleConfirmClose}
        onConfirm={handleConfirmAction}
        title={confirmState.title}
        message={confirmState.message}
        confirmText={confirmState.confirmText}
        cancelText={confirmState.cancelText}
        type={confirmState.type}
      />
    </ModalContext.Provider>
  );
};

export const useModal = () => {
  const context = useContext(ModalContext);
  if (context === undefined) {
    throw new Error('useModal must be used within a ModalProvider');
  }
  return context;
};

// Export backward compatible hooks
export { useAlert as useAlertHook, useConfirm as useConfirmHook } from '../components/Modal';
