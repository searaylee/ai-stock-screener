import { useState } from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Filter, Settings, ChevronLeft, ChevronRight } from 'lucide-react';
import { cn } from '@/lib/utils';

interface NavItem {
  path: string;
  label: string;
  icon: React.ReactNode;
}

const navItems: NavItem[] = [
  {
    path: '/',
    label: 'Dashboard',
    icon: <LayoutDashboard size={20} />,
  },
  {
    path: '/screener',
    label: 'Screener',
    icon: <Filter size={20} />,
  },
  {
    path: '/settings',
    label: 'Settings',
    icon: <Settings size={20} />,
  },
];

export const Sidebar = () => {
  const [isCollapsed, setIsCollapsed] = useState(false);

  return (
    <aside
      className={cn(
        'fixed left-0 top-16 bottom-0 bg-[#0d1117] border-r border-[#2a3150] transition-all duration-300 z-40',
        isCollapsed ? 'w-16' : 'w-64'
      )}
    >
      <div className="flex flex-col h-full">
        {/* Navigation Items */}
        <nav className="flex-1 px-3 py-6 space-y-2">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3 py-2.5 rounded-md transition-all',
                  'text-[#94a3b8] hover:text-[#e2e8f0] hover:bg-[#161b2e]',
                  isActive && 'bg-[#3b82f6] text-white hover:bg-[#2563eb]',
                  isCollapsed && 'justify-center'
                )
              }
            >
              {item.icon}
              {!isCollapsed && <span className="text-sm font-medium">{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        {/* Version Info */}
        {!isCollapsed && (
          <div className="px-6 py-4 border-t border-[#2a3150]">
            <p className="text-xs text-[#64748b]">Version 1.0.0</p>
          </div>
        )}

        {/* Collapse Toggle Button */}
        <button
          onClick={() => setIsCollapsed(!isCollapsed)}
          className={cn(
            'absolute -right-3 top-6 w-6 h-6 rounded-full',
            'bg-[#2a3150] border border-[#3b4b6e]',
            'flex items-center justify-center',
            'text-[#94a3b8] hover:text-[#e2e8f0] hover:bg-[#3a405e]',
            'transition-all'
          )}
        >
          {isCollapsed ? <ChevronRight size={14} /> : <ChevronLeft size={14} />}
        </button>
      </div>
    </aside>
  );
};
