import React, { useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import { Select } from '@/components/ui/Select';
import { Input } from '@/components/ui/Input';
import { Button } from '@/components/ui/Button';
import { Slider } from '@/components/ui/Slider';
import { X, Plus, Save, CheckCircle } from 'lucide-react';

export default function Settings() {
  // 默认市场
  const [defaultMarket, setDefaultMarket] = useState<'CN' | 'HK' | 'US'>('CN');

  // 策略权重
  const [weights, setWeights] = useState({
    fundamental: 40,
    technical: 30,
    sentiment: 30,
  });

  // 数据刷新间隔
  const [refreshInterval, setRefreshInterval] = useState(60);

  // 主题
  const [theme, setTheme] = useState('dark');

  // 自选股列表
  const [watchlist, setWatchlist] = useState<string[]>([
    '600519.SH',
    '000858.SZ',
    '600036.SH',
  ]);
  const [newStock, setNewStock] = useState('');

  // 保存成功提示
  const [saveSuccess, setSaveSuccess] = useState(false);

  // 权重总和验证
  const totalWeight = weights.fundamental + weights.technical + weights.sentiment;
  const isValidWeight = totalWeight === 100;

  // 更新权重
  const updateWeight = (key: keyof typeof weights, value: number) => {
    setWeights((prev) => {
      const newWeights = { ...prev, [key]: value };
      
      // 自动调整其他权重以保持总和为100
      const others = Object.keys(newWeights).filter((k) => k !== key) as Array<keyof typeof weights>;
      const remaining = 100 - value;
      const otherSum = others.reduce((sum, k) => sum + prev[k], 0);
      
      if (otherSum > 0) {
        others.forEach((k) => {
          newWeights[k] = Math.round((prev[k] / otherSum) * remaining);
        });
      } else {
        const perOther = Math.floor(remaining / others.length);
        others.forEach((k, i) => {
          newWeights[k] = i === 0 ? remaining - perOther * (others.length - 1) : perOther;
        });
      }

      return newWeights;
    });
  };

  // 添加自选股
  const handleAddStock = () => {
    if (newStock.trim() && !watchlist.includes(newStock.trim())) {
      setWatchlist([...watchlist, newStock.trim()]);
      setNewStock('');
    }
  };

  // 删除自选股
  const handleRemoveStock = (symbol: string) => {
    setWatchlist(watchlist.filter((s) => s !== symbol));
  };

  // 保存设置
  const handleSave = () => {
    // 这里应该调用API保存设置
    // 暂时只显示成功提示
    const settings = {
      defaultMarket,
      weights,
      refreshInterval,
      theme,
      watchlist,
    };

    console.log('Saving settings:', settings);
    
    // 保存到 localStorage 作为临时方案
    localStorage.setItem('app-settings', JSON.stringify(settings));

    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
  };

  // 从 localStorage 加载设置
  React.useEffect(() => {
    const savedSettings = localStorage.getItem('app-settings');
    if (savedSettings) {
      try {
        const parsed = JSON.parse(savedSettings);
        if (parsed.defaultMarket) setDefaultMarket(parsed.defaultMarket);
        if (parsed.weights) setWeights(parsed.weights);
        if (parsed.refreshInterval) setRefreshInterval(parsed.refreshInterval);
        if (parsed.theme) setTheme(parsed.theme);
        if (parsed.watchlist) setWatchlist(parsed.watchlist);
      } catch (err) {
        console.error('Failed to load settings:', err);
      }
    }
  }, []);

  return (
    <div className="min-h-screen bg-[#0a0e1a] text-white p-8">
      <div className="max-w-4xl mx-auto">
        {/* 标题 */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-slate-200 mb-2">设置</h1>
          <p className="text-slate-400 text-sm">个性化配置您的选股助手</p>
        </div>

        {/* 保存成功提示 */}
        {saveSuccess && (
          <div className="mb-6 bg-emerald-500/10 border border-emerald-500/30 rounded-lg p-4 flex items-center gap-3 animate-in fade-in slide-in-from-top-2">
            <CheckCircle className="w-5 h-5 text-emerald-500" />
            <p className="text-emerald-400 text-sm">设置已保存成功</p>
          </div>
        )}

        {/* 设置表单 */}
        <Card>
          <CardHeader>
            <CardTitle>基本设置</CardTitle>
          </CardHeader>
          <CardContent className="space-y-8">
            {/* 默认市场 */}
            <div>
              <Select
                label="默认市场"
                value={defaultMarket}
                onChange={(e) => setDefaultMarket(e.target.value as 'CN' | 'HK' | 'US')}
                options={[
                  { value: 'CN', label: 'A股市场' },
                  { value: 'HK', label: '港股市场' },
                  { value: 'US', label: '美股市场' },
                ]}
              />
              <p className="text-xs text-slate-500 mt-2">选择您最常使用的市场</p>
            </div>

            {/* 策略权重配置 */}
            <div>
              <div className="flex items-center justify-between mb-4">
                <label className="text-sm font-medium text-slate-300">
                  默认策略权重配置
                </label>
                <span
                  className={`text-sm font-medium ${
                    isValidWeight ? 'text-emerald-500' : 'text-red-500'
                  }`}
                >
                  总计: {totalWeight}%
                </span>
              </div>

              <div className="space-y-6">
                <Slider
                  label="基本面权重"
                  min={0}
                  max={100}
                  value={weights.fundamental}
                  onChange={(value) => updateWeight('fundamental', value)}
                />

                <Slider
                  label="技术面权重"
                  min={0}
                  max={100}
                  value={weights.technical}
                  onChange={(value) => updateWeight('technical', value)}
                />

                <Slider
                  label="舆情权重"
                  min={0}
                  max={100}
                  value={weights.sentiment}
                  onChange={(value) => updateWeight('sentiment', value)}
                />
              </div>

              <p className="text-xs text-slate-500 mt-3">
                调整各策略的默认权重，总和需为100%
              </p>
            </div>

            {/* 数据刷新间隔 */}
            <div>
              <Input
                label="数据刷新间隔 (秒)"
                type="number"
                min={10}
                max={300}
                value={refreshInterval}
                onChange={(e) => setRefreshInterval(Number(e.target.value))}
              />
              <p className="text-xs text-slate-500 mt-2">
                设置自动刷新数据的时间间隔，建议60秒以上
              </p>
            </div>

            {/* 主题选择 */}
            <div>
              <Select
                label="界面主题"
                value={theme}
                onChange={(e) => setTheme(e.target.value)}
                options={[
                  { value: 'dark', label: '暗色主题' },
                  { value: 'light', label: '亮色主题（开发中）' },
                ]}
                disabled={theme !== 'dark'}
              />
              <p className="text-xs text-slate-500 mt-2">
                目前仅支持暗色主题，亮色主题正在开发中
              </p>
            </div>

            {/* 自选股管理 */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-3">
                自选股管理
              </label>

              {/* 添加自选股 */}
              <div className="flex gap-2 mb-4">
                <Input
                  placeholder="输入股票代码，如 600519.SH"
                  value={newStock}
                  onChange={(e) => setNewStock(e.target.value)}
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') {
                      handleAddStock();
                    }
                  }}
                  className="flex-1"
                />
                <Button
                  onClick={handleAddStock}
                  variant="secondary"
                  className="flex items-center gap-2"
                >
                  <Plus className="w-4 h-4" />
                  添加
                </Button>
              </div>

              {/* 自选股列表 */}
              {watchlist.length > 0 ? (
                <div className="space-y-2">
                  {watchlist.map((symbol) => (
                    <div
                      key={symbol}
                      className="flex items-center justify-between p-3 bg-[#0a0e1a] border border-[#2a3150] rounded-lg"
                    >
                      <span className="text-sm text-slate-200 font-mono">{symbol}</span>
                      <button
                        onClick={() => handleRemoveStock(symbol)}
                        className="text-slate-400 hover:text-red-400 transition-colors"
                      >
                        <X className="w-4 h-4" />
                      </button>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="p-8 text-center bg-[#0a0e1a] border border-[#2a3150] rounded-lg">
                  <p className="text-slate-500 text-sm">暂无自选股</p>
                </div>
              )}

              <p className="text-xs text-slate-500 mt-3">
                管理您的自选股列表，方便快速访问
              </p>
            </div>
          </CardContent>
        </Card>

        {/* 保存按钮 */}
        <div className="mt-6 flex items-center justify-end gap-4">
          <Button
            variant="secondary"
            onClick={() => {
              // 重置为默认值
              setDefaultMarket('CN');
              setWeights({ fundamental: 40, technical: 30, sentiment: 30 });
              setRefreshInterval(60);
              setTheme('dark');
            }}
          >
            重置默认
          </Button>
          <Button
            onClick={handleSave}
            disabled={!isValidWeight}
            className="flex items-center gap-2"
          >
            <Save className="w-4 h-4" />
            保存设置
          </Button>
        </div>

        {/* 免责声明 */}
        <div className="mt-8 p-4 bg-[#161b2e] border border-[#2a3150] rounded-lg">
          <p className="text-xs text-slate-500 text-center">
            * 设置将保存在本地浏览器，清除浏览器缓存将导致设置丢失
          </p>
        </div>
      </div>
    </div>
  );
}
