import React from 'react';
import {
  ComposedChart,
  Bar,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts';

interface MACDData {
  date: string;
  DIF: number;
  DEA: number;
  MACD: number;
}

interface RSIData {
  date: string;
  RSI: number;
}

interface IndicatorChartProps {
  type: 'MACD' | 'RSI';
  data: MACDData[] | RSIData[];
}

const IndicatorChart: React.FC<IndicatorChartProps> = ({ type, data }) => {
  if (type === 'MACD') {
    const macdData = data as MACDData[];
    return (
      <div className="space-y-2">
        <h3 className="text-sm font-medium text-slate-300">MACD指标</h3>
        <ResponsiveContainer width="100%" height={200}>
          <ComposedChart data={macdData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a3150" />
            <XAxis
              dataKey="date"
              tick={{ fill: '#94a3b8', fontSize: 10 }}
              stroke="#2a3150"
            />
            <YAxis
              tick={{ fill: '#94a3b8', fontSize: 10 }}
              stroke="#2a3150"
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#161b2e',
                border: '1px solid #2a3150',
                borderRadius: '8px',
                color: '#e2e8f0',
              }}
              labelStyle={{ color: '#e2e8f0' }}
            />
            <Legend
              wrapperStyle={{ color: '#94a3b8', fontSize: 12 }}
            />
            <ReferenceLine y={0} stroke="#2a3150" />
            <Bar
              dataKey="MACD"
              fill="#3b82f6"
              opacity={0.6}
              name="MACD柱"
            />
            <Line
              type="monotone"
              dataKey="DIF"
              stroke="#10b981"
              strokeWidth={2}
              dot={false}
              name="DIF线"
            />
            <Line
              type="monotone"
              dataKey="DEA"
              stroke="#ef4444"
              strokeWidth={2}
              dot={false}
              name="DEA线"
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    );
  }

  if (type === 'RSI') {
    const rsiData = data as RSIData[];
    return (
      <div className="space-y-2">
        <h3 className="text-sm font-medium text-slate-300">RSI指标</h3>
        <ResponsiveContainer width="100%" height={200}>
          <ComposedChart data={rsiData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a3150" />
            <XAxis
              dataKey="date"
              tick={{ fill: '#94a3b8', fontSize: 10 }}
              stroke="#2a3150"
            />
            <YAxis
              domain={[0, 100]}
              tick={{ fill: '#94a3b8', fontSize: 10 }}
              stroke="#2a3150"
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#161b2e',
                border: '1px solid #2a3150',
                borderRadius: '8px',
                color: '#e2e8f0',
              }}
              labelStyle={{ color: '#e2e8f0' }}
            />
            <Legend
              wrapperStyle={{ color: '#94a3b8', fontSize: 12 }}
            />
            <ReferenceLine
              y={70}
              stroke="#ef4444"
              strokeDasharray="3 3"
              label={{ value: '超买', fill: '#ef4444', fontSize: 10 }}
            />
            <ReferenceLine
              y={30}
              stroke="#10b981"
              strokeDasharray="3 3"
              label={{ value: '超卖', fill: '#10b981', fontSize: 10 }}
            />
            <Line
              type="monotone"
              dataKey="RSI"
              stroke="#f59e0b"
              strokeWidth={2}
              dot={false}
              name="RSI"
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    );
  }

  return null;
};

export default IndicatorChart;
