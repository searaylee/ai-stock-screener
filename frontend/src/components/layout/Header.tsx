import { useState } from 'react';
import { Search, BarChart3 } from 'lucide-react';
import { Input } from '@/components/ui/Input';
import { Button } from '@/components/ui/Button';

type Market = 'A股' | '港股' | '美股';

export const Header = () => {
  const [selectedMarket, setSelectedMarket] = useState<Market>('A股');
  const [searchQuery, setSearchQuery] = useState('');

  return (
    <header className="fixed top-0 left-0 right-0 h-16 bg-[#0d1117] border-b border-[#2a3150] z-50">
      <div className="h-full px-6 flex items-center justify-between gap-6">
        {/* Logo and Title */}
        <div className="flex items-center gap-3 min-w-fit">
          <BarChart3 className="text-[#3b82f6]" size={28} />
          <h1 className="text-xl font-bold text-[#e2e8f0] whitespace-nowrap">
            AI Stock Screener
          </h1>
        </div>

        {/* Search Box */}
        <div className="flex-1 max-w-md">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-[#94a3b8]" size={18} />
            <input
              type="text"
              placeholder="搜索股票代码或名称..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-[#161b2e] border border-[#2a3150] rounded-md pl-10 pr-4 py-2 text-sm text-[#e2e8f0] placeholder:text-[#64748b] focus:outline-none focus:ring-2 focus:ring-[#3b82f6] focus:border-transparent"
            />
          </div>
        </div>

        {/* Market Switcher */}
        <div className="flex items-center gap-2 min-w-fit">
          {(['A股', '港股', '美股'] as Market[]).map((market) => (
            <Button
              key={market}
              variant={selectedMarket === market ? 'primary' : 'ghost'}
              size="sm"
              onClick={() => setSelectedMarket(market)}
            >
              {market}
            </Button>
          ))}
        </div>
      </div>
    </header>
  );
};
