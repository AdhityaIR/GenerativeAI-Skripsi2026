'use client';

import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

const COLORS = [
  '#4361ee',
  '#ff9e00',
  '#4cc9f0',
  '#f72585',
  '#966fff',
  '#32cd32',
];

const BLOOM_LABELS = {
  C1: 'C1 - Mengingat',
  C2: 'C2 - Memahami',
  C3: 'C3 - Mengaplikasikan',
  C4: 'C4 - Menganalisis',
  C5: 'C5 - Mengevaluasi',
  C6: 'C6 - Mencipta',
};

interface BloomChartProps {
  data: Record<string, number>;
}

export function BloomChart({ data }: BloomChartProps) {
  const chartData = Object.entries(data).map(([key, value]) => ({
    name: BLOOM_LABELS[key as keyof typeof BLOOM_LABELS],
    value,
  }));
  
  return (
    <ResponsiveContainer width="100%" height="100%">
      <PieChart>
        <Pie
          data={chartData}
          cx="50%"
          cy="50%"
          labelLine={false}
          outerRadius={100}
          fill="#8884d8"
          dataKey="value"
          label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
        >
          {chartData.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip />
        <Legend />
      </PieChart>
    </ResponsiveContainer>
  );
}