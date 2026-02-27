import { ReactNode, HTMLAttributes, useState } from 'react';
import { ChevronUp, ChevronDown } from 'lucide-react';
import { cn } from '@/lib/utils';

interface TableProps extends HTMLAttributes<HTMLTableElement> {
  children: ReactNode;
}

export const Table = ({ children, className, ...props }: TableProps) => {
  return (
    <div className="w-full overflow-x-auto">
      <table
        className={cn('w-full border-collapse', className)}
        {...props}
      >
        {children}
      </table>
    </div>
  );
};

interface TableHeaderProps extends HTMLAttributes<HTMLTableSectionElement> {
  children: ReactNode;
}

export const TableHeader = ({ children, className, ...props }: TableHeaderProps) => {
  return (
    <thead className={cn('bg-[#0a0e1a] border-b border-[#2a3150]', className)} {...props}>
      {children}
    </thead>
  );
};

interface TableBodyProps extends HTMLAttributes<HTMLTableSectionElement> {
  children: ReactNode;
}

export const TableBody = ({ children, className, ...props }: TableBodyProps) => {
  return (
    <tbody className={className} {...props}>
      {children}
    </tbody>
  );
};

interface TableRowProps extends HTMLAttributes<HTMLTableRowElement> {
  children: ReactNode;
}

export const TableRow = ({ children, className, ...props }: TableRowProps) => {
  return (
    <tr
      className={cn(
        'border-b border-[#2a3150] hover:bg-[#161b2e]/50 transition-colors',
        className
      )}
      {...props}
    >
      {children}
    </tr>
  );
};

interface TableHeadProps extends HTMLAttributes<HTMLTableCellElement> {
  children: ReactNode;
  sortable?: boolean;
  onSort?: () => void;
  sortDirection?: 'asc' | 'desc' | null;
}

export const TableHead = ({ 
  children, 
  className, 
  sortable, 
  onSort, 
  sortDirection,
  ...props 
}: TableHeadProps) => {
  return (
    <th
      className={cn(
        'px-4 py-3 text-left text-sm font-semibold text-[#94a3b8]',
        sortable && 'cursor-pointer select-none hover:text-[#e2e8f0]',
        className
      )}
      onClick={sortable ? onSort : undefined}
      {...props}
    >
      <div className="flex items-center gap-2">
        {children}
        {sortable && (
          <div className="flex flex-col">
            <ChevronUp 
              size={12} 
              className={cn(
                'transition-colors',
                sortDirection === 'asc' ? 'text-[#3b82f6]' : 'text-[#64748b]'
              )}
            />
            <ChevronDown 
              size={12} 
              className={cn(
                'transition-colors -mt-1',
                sortDirection === 'desc' ? 'text-[#3b82f6]' : 'text-[#64748b]'
              )}
            />
          </div>
        )}
      </div>
    </th>
  );
};

interface TableCellProps extends HTMLAttributes<HTMLTableCellElement> {
  children: ReactNode;
}

export const TableCell = ({ children, className, ...props }: TableCellProps) => {
  return (
    <td
      className={cn('px-4 py-3 text-sm text-[#e2e8f0]', className)}
      {...props}
    >
      {children}
    </td>
  );
};
