import React from 'react';
import {
  LineChart as RechartsLineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';

interface LineChartProps {
  data: any[];
  dataKey: string;
  xKey: string;
  height?: number;
  color?: string;
}

const LineChart: React.FC<LineChartProps> = ({
  data,
  dataKey,
  xKey,
  height = 300,
  color = '#3b82f6',
}) => {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <RechartsLineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#2a3150" />
        <XAxis
          dataKey={xKey}
          tick={{ fill: '#94a3b8', fontSize: 12 }}
          stroke="#2a3150"
        />
        <YAxis
          tick={{ fill: '#94a3b8', fontSize: 12 }}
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
        <Line
          type="monotone"
          dataKey={dataKey}
          stroke={color}
          strokeWidth={2}
          dot={{ fill: color, r: 3 }}
          activeDot={{ r: 5 }}
        />
      </RechartsLineChart>
    </ResponsiveContainer>
  );
};

export default LineChart;
