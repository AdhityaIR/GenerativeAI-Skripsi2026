import { ButtonHTMLAttributes, forwardRef } from 'react';
import { cn } from '@/lib/utils';
import { Spinner } from '@/components/ui/Spinner';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'danger' | 'success';
  size?: 'sm' | 'md' | 'lg';
  isLoading?: boolean;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', isLoading, children, disabled, ...props }, ref) => {
    const baseStyles = 'inline-flex items-center justify-center font-semibold rounded-lg transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-offset-2';
    
    const variants = {
      primary: 'bg-gradient-to-r from-primary to-secondary text-white hover:translate-y-[-3px] shadow-lg hover:shadow-xl focus:ring-primary',
      secondary: 'bg-white text-primary border-2 border-primary hover:bg-primary/5 focus:ring-primary',
      danger: 'bg-danger text-white hover:bg-danger/90 focus:ring-danger',
      success: 'bg-success text-white hover:bg-success/90 focus:ring-success',
    };
    
    const sizes = {
      sm: 'px-4 py-2 text-sm',
      md: 'px-7 py-4 text-base',
      lg: 'px-10 py-5 text-lg',
    };
    
    return (
      <button
        ref={ref}
        className={cn(baseStyles, variants[variant], sizes[size], className)}
        disabled={disabled || isLoading}
        {...props}
      >
        {isLoading && <Spinner className="mr-2" />}
        {children}
      </button>
    );
  }
);

Button.displayName = 'Button';