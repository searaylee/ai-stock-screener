import { ReactNode } from 'react';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/lib/utils';

const badgeVariants = cva(
  'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold transition-colors',
  {
    variants: {
      variant: {
        default: 'bg-[#2a3150] text-[#e2e8f0] border border-[#3b4b6e]',
        success: 'bg-[#10b981]/10 text-[#10b981] border border-[#10b981]/30',
        danger: 'bg-[#ef4444]/10 text-[#ef4444] border border-[#ef4444]/30',
        warning: 'bg-[#f59e0b]/10 text-[#f59e0b] border border-[#f59e0b]/30',
      },
    },
    defaultVariants: {
      variant: 'default',
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {
  children: ReactNode;
}

export const Badge = ({ className, variant, children, ...props }: BadgeProps) => {
  return (
    <div className={cn(badgeVariants({ variant }), className)} {...props}>
      {children}
    </div>
  );
};
