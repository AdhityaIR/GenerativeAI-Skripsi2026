'use client';

import { useEffect, useState } from 'react';
import { createPortal } from 'react-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { CheckCircle, XCircle, AlertTriangle, Info } from 'lucide-react';
import { cn } from '@/lib/utils';

interface ToastProps {
  message: string;
  type?: 'success' | 'error' | 'warning' | 'info';
  duration?: number;
  onClose: () => void;
}

const icons = {
  success: CheckCircle,
  error: XCircle,
  warning: AlertTriangle,
  info: Info,
};

const styles = {
  success: 'bg-green-50 text-green-800 border-green-200',
  error: 'bg-red-50 text-red-800 border-red-200',
  warning: 'bg-yellow-50 text-yellow-800 border-yellow-200',
  info: 'bg-blue-50 text-blue-800 border-blue-200',
};

export function Toast({ message, type = 'info', duration = 3000, onClose }: ToastProps) {
  const Icon = icons[type];
  
  useEffect(() => {
    const timer = setTimeout(onClose, duration);
    return () => clearTimeout(timer);
  }, [duration, onClose]);
  
  return createPortal(
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, x: 100 }}
        animate={{ opacity: 1, x: 0 }}
        exit={{ opacity: 0, x: 100 }}
        className={cn(
          'fixed top-20 right-20 z-50 px-6 py-4 rounded-lg border shadow-lg min-w-[300px]',
          styles[type]
        )}
      >
        <div className="flex items-center gap-3">
          <Icon className="w-5 h-5" />
          <span className="font-medium">{message}</span>
        </div>
      </motion.div>
    </AnimatePresence>,
    document.body
  );
}

// Toast Manager Hook
let toastCallback: ((toast: Omit<ToastProps, 'onClose'>) => void) | null = null;

export function useToast() {
  const [toast, setToast] = useState<Omit<ToastProps, 'onClose'> | null>(null);
  
  useEffect(() => {
    toastCallback = (toastData) => {
      setToast(toastData);
    };
    
    return () => {
      toastCallback = null;
    };
  }, []);
  
  const showToast = (message: string, type?: ToastProps['type']) => {
    if (toastCallback) {
      toastCallback({ message, type });
    }
  };
  
  return { toast, setToast, showToast };
}

export function ToastContainer() {
  const { toast, setToast } = useToast();
  
  if (!toast) return null;
  
  return (
    <Toast
      {...toast}
      onClose={() => setToast(null)}
    />
  );
}