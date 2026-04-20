import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const mockPriceData = [
  { time: '00:00', price: 67000, volume: 45000 },
  { time: '04:00', price: 67250, volume: 52000 },
  { time: '08:00', price: 66800, volume: 48000 },
  { time: '12:00', price: 67450, volume: 58000 },
  { time: '16:00', price: 67300, volume: 51000 },
  { time: '20:00', price: 67600, volume: 62000 },
  { time: '24:00', price: 67550, volume: 55000 },
];

const mockAnalysis = {
  price: 67550,
  change24h: 2.5,
  marketCap: 1320000000000,
  volume24h: 35000000000,
  dominance: 47.2,
  fearGreed: 72,
  timeframes: [
    { name: '1M', trend: 'STRONG UP', rsi: 72, strength: 85 },
    { name: '5M', trend: 'UP', rsi: 68, strength: 78 },
    { name: '15M', trend: 'UP', rsi: 65, strength: 75 },
    { name: '1H', trend: 'STRONG UP', rsi: 72, strength: 82 },
    { name: '4H', trend: 'UP', rsi: 60, strength: 70 },
    { name: '1D', trend: 'STRONG UP', rsi: 62, strength: 78 },
  ],
};

const getTrendColor = (trend) => {
  if (trend.includes('UP')) return 'var(--color-success)';
  if (trend.includes('DOWN')) return 'var(--color-danger)';
  return 'var(--color-warning)';
};

export default function Dashboard() {
  const [data] = useState(mockAnalysis);
  const [priceData] = useState(mockPriceData);

  return (
    <Layout title="Bitcoin Elite Analysis">
      {/* Stats Grid */}
      <div className="grid-cols-responsive" style={{ marginBottom: '32px' }}>
        <div className="card">
          <p style={{ color: 'var(--text-gray-400)', fontSize: '14px', marginBottom: '8px' }}>Current Price</p>
          <p style={{ fontSize: '30px', fontWeight: 'bold' }}>${data.price.toLocaleString()}</p>
          <p style={{ fontSize: '14px', marginTop: '8px', color: data.change24h > 0 ? 'var(--color-success)' : 'var(--color-danger)' }}>
            {data.change24h > 0 ? '↑' : '↓'} {Math.abs(data.change24h)}% (24h)
          </p>
        </div>
        <div className="card">
          <p style={{ color: 'var(--text-gray-400)', fontSize: '14px', marginBottom: '8px' }}>Market Cap</p>
          <p style={{ fontSize: '30px', fontWeight: 'bold' }}>${(data.marketCap / 1e12).toFixed(2)}T</p>
          <p style={{ fontSize: '14px', marginTop: '8px', color: 'var(--color-primary)' }}>Bitcoin</p>
        </div>
        <div className="card">
          <p style={{ color: 'var(--text-gray-400)', fontSize: '14px', marginBottom: '8px' }}>Dominance</p>
          <p style={{ fontSize: '30px', fontWeight: 'bold' }}>{data.dominance}%</p>
          <p style={{ fontSize: '14px', marginTop: '8px', color: 'var(--text-gray-400)' }}>Market Share</p>
        </div>
        <div className="card">
          <p style={{ color: 'var(--text-gray-400)', fontSize: '14px', marginBottom: '8px' }}>Fear & Greed</p>
          <p style={{ fontSize: '30px', fontWeight: 'bold', color: 'var(--color-primary)' }}>{data.fearGreed}</p>
          <p style={{ fontSize: '14px', marginTop: '8px', color: 'var(--color-warning)' }}>Greed Zone 🔥</p>
        </div>
      </div>

      {/* Charts */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '24px', marginBottom: '32px' }}>
        <div className="card">
          <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>24h Price Action</h3>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={priceData}>
              <defs>
                <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#f7931a" stopOpacity={0.8} />
                  <stop offset="95%" stopColor="#f7931a" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#333" />
              <XAxis dataKey="time" stroke="#666" />
              <YAxis stroke="#666" />
              <Tooltip contentStyle={{ backgroundColor: '#1a1f2e', border: '1px solid #333' }} formatter={(v) => `$${v.toLocaleString()}`} />
              <Area type="monotone" dataKey="price" stroke="#f7931a" fillOpacity={1} fill="url(#colorPrice)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>24h Volume</h3>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={priceData}>
              <defs>
                <linearGradient id="colorVolume" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.8} />
                  <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#333" />
              <XAxis dataKey="time" stroke="#666" />
              <YAxis stroke="#666" />
              <Tooltip contentStyle={{ backgroundColor: '#1a1f2e', border: '1px solid #333' }} formatter={(v) => `$${(v / 1e6).toFixed(0)}M`} />
              <Area type="monotone" dataKey="volume" stroke="#3b82f6" fillOpacity={1} fill="url(#colorVolume)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Timeframe Analysis */}
      <div className="card">
        <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>Multi-Timeframe Analysis</h3>
        <div style={{ overflowX: 'auto' }}>
          <table className="table">
            <thead>
              <tr>
                <th>Timeframe</th>
                <th>Trend</th>
                <th>RSI</th>
                <th>Strength</th>
              </tr>
            </thead>
            <tbody>
              {data.timeframes.map((tf, idx) => (
                <tr key={idx}>
                  <td style={{ fontWeight: '600' }}>{tf.name}</td>
                  <td>
                    <span className="badge" style={{ color: getTrendColor(tf.trend), backgroundColor: getTrendColor(tf.trend) + '33' }}>
                      {tf.trend}
                    </span>
                  </td>
                  <td style={{ color: tf.rsi > 70 ? 'var(--color-danger)' : tf.rsi < 30 ? 'var(--color-success)' : 'inherit' }}>
                    {tf.rsi}
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <div style={{ width: '96px', backgroundColor: 'var(--bg-dark-lighter)', borderRadius: '9999px', height: '8px' }}>
                        <div style={{ width: `${tf.strength}%`, backgroundColor: 'var(--color-primary)', borderRadius: '9999px', height: '8px' }} />
                      </div>
                      <span style={{ fontSize: '14px' }}>{tf.strength}%</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div style={{ marginTop: '32px', padding: '16px', backgroundColor: 'rgba(247,147,26,0.1)', border: '1px solid rgba(247,147,26,0.3)', borderRadius: '8px' }}>
        <p style={{ fontSize: '14px', color: 'var(--text-gray)' }}>
          💡 <strong>Tip:</strong> Next analysis update in 4m 52s • Telegram alerts: Enabled
        </p>
      </div>
    </Layout>
  );
}
