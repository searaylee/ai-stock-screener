import { SelectHTMLAttributes } from 'react';
import { ChevronDown } from 'lucide-react';
import { cn } from '@/lib/utils';

interface SelectOption {
  value: string;
  label: string;
}

interface SelectProps extends Omit<SelectHTMLAttributes<HTMLSelectElement>, 'className'> {
  options: SelectOption[];
  className?: string;
  label?: string;
}

export const Select = ({ options, className, label, ...props }: SelectProps) => {
  return (
    <div className={cn('relative', className)}>
      {label && (
        <label className="block text-sm text-[#94a3b8] mb-2">
          {label}
        </label>
      )}
      <div className="relative">
        <select
          className={cn(
            'w-full appearance-none bg-[#161b2e] border border-[#2a3150] rounded-md px-4 py-2',
            'text-[#e2e8f0] text-sm',
            'focus:outline-none focus:ring-2 focus:ring-[#3b82f6] focus:border-transparent',
            'cursor-pointer',
            'pr-10'
          )}
          {...props}
        >
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        <ChevronDown 
          className="absolute right-3 top-1/2 -translate-y-1/2 text-[#94a3b8] pointer-events-none" 
          size={16}
        />
      </div>
    </div>
  );
};
