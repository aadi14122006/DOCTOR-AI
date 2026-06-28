import React from 'react';
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts';

interface ChartData {
  date: string;
  value: number;
}

export const Dashboard: React.FC<{ wellnessData: ChartData[]; symptomData: ChartData[]; adherence: number }> = ({ wellnessData, symptomData, adherence }) => {
  return (
    <div className="flex flex-col gap-8 p-6 bg-white/70 dark:bg-black/70 backdrop-blur-sm rounded-xl shadow-lg">
      <h2 className="text-2xl font-semibold text-gray-800 dark:text-gray-200">Dashboard</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Medication Adherence */}
        <div className="flex flex-col items-center bg-white/60 dark:bg-gray-800/60 rounded-lg p-4 shadow">
          <p className="text-lg font-medium text-gray-700 dark:text-gray-300">Medication Adherence</p>
          <p className="text-4xl font-bold text-indigo-600 dark:text-indigo-400">{adherence}%</p>
        </div>
        {/* Wellness Trend */}
        <div className="bg-white/60 dark:bg-gray-800/60 rounded-lg p-4 shadow">
          <h3 className="text-lg font-medium text-gray-700 dark:text-gray-300 mb-2">Wellness Trends</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={wellnessData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" stroke={"#555"} />
              <YAxis stroke={"#555"} />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#8884d8" dot={{ r: 3 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        {/* Symptom Trend */}
        <div className="bg-white/60 dark:bg-gray-800/60 rounded-lg p-4 shadow">
          <h3 className="text-lg font-medium text-gray-700 dark:text-gray-300 mb-2">Symptom Severity</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={symptomData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" stroke={"#555"} />
              <YAxis stroke={"#555"} />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#82ca9d" dot={{ r: 3 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};
