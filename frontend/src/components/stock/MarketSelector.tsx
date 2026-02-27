import React from 'react';

interface MarketSelectorProps {
  value: 'US' | 'HK' | 'CN';
  onChange: (market: 'US' | 'HK' | 'CN') => void;
}

const MarketSelector: React.FC<MarketSelectorProps> = ({ value, onChange }) => {
  const markets = [
    { key: 'CN' as const, label: 'A股' },
    { key: 'HK' as const, label: '港股' },
    { key: 'US' as const, label: '美股' },
  ];

  return (
    <div className="flex gap-2">
      {markets.map((market) => (
        <button
          key={market.key}
          onClick={() => onChange(market.key)}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200
            ${
              value === market.key
                ? 'bg-[#3b82f6] text-white shadow-lg shadow-[#3b82f6]/20'
                : 'bg-[#161b2e] text-slate-400 border border-[#2a3150] hover:border-[#3b82f6] hover:text-slate-200'
            }`}
        >
          {market.label}
        </button>
      ))}
    </div>
  );
};

export default MarketSelector;
