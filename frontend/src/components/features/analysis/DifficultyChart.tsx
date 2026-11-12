'use client';

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const COLORS = ['#4cc9f0', '#ff9e00', '#f72585'];

interface DifficultyChartProps {
  data: Record<string, number>;
}

export function DifficultyChart({ data }: DifficultyChartProps) {
  const chartData = [
    { name: 'Rendah', value: data['Rendah'] || 0 },
    { name: 'Sedang', value: data['Sedang'] || 0 },
    { name: 'Tinggi', value: data['Tinggi'] || 0 },
  ];
  
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="name" />
        <YAxis allowDecimals={false} />
        <Tooltip />
        <Bar dataKey="value" fill="#8884d8">
          {chartData.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={COLORS[index]} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}