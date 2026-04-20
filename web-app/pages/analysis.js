import React, { useState } from 'react';
import Layout from '../components/Layout';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ComposedChart, Bar } from 'recharts';

const analysisData = [
  { time: '00:00', price: 67000, ema9: 67050, ema21: 67100, ema50: 67150, rsi: 45 },
  { time: '04:00', price: 67250, ema9: 67150, ema21: 67120, ema50: 67140, rsi: 52 },
  { time: '08:00', price: 66800, ema9: 67000, ema21: 67110, ema50: 67135, rsi: 48 },
  { time: '12:00', price: 67450, ema9: 67200, ema21: 67130, ema50: 67145, rsi: 65 },
  { time: '16:00', price: 67300, ema9: 67250, ema21: 67140, ema50: 67148, rsi: 62 },
  { time: '20:00', price: 67600, ema9: 67400, ema21: 67150, ema50: 67152, rsi: 72 },
  { time: '24:00', price: 67550, ema9: 67475, ema21: 67160, ema50: 67155, rsi: 70 },
];

const timeframes = [
  { id: '1m', label: '1 Minute' }, { id: '5m', label: '5 Minutes' },
  { id: '15m', label: '15 Minutes' }, { id: '1h', label: '1 Hour' },
  { id: '4h', label: '4 Hours' }, { id: '1d', label: '1 Day' },
  { id: '1w', label: '1 Week' }, { id: '1M', label: '1 Month' },
];

export default function Analysis() {
  const [selectedTimeframe, setSelectedTimeframe] = useState('1h');

  return (
    <Layout title="Technical Analysis">
      {/* Timeframe Selector */}
      <div style={{ display: 'flex', gap: '8px', marginBottom: '24px', flexWrap: 'wrap' }}>
        {timeframes.map((tf) => (
          <button
            key={tf.id}
            onClick={() => setSelectedTimeframe(tf.id)}
            className={selectedTimeframe === tf.id ? 'btn btn-primary' : 'btn btn-secondary'}
          >
            {tf.label}
          </button>
        ))}
      </div>

      {/* Main Chart */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>
          BTC/{selectedTimeframe.toUpperCase()} Chart with Indicators
        </h3>
        <ResponsiveContainer width="100%" height={400}>
          <ComposedChart data={analysisData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#333" />
            <XAxis dataKey="time" stroke="#666" />
            <YAxis yAxisId="left" stroke="#666" />
            <YAxis yAxisId="right" orientation="right" stroke="#666" />
            <Tooltip
              contentStyle={{ backgroundColor: '#1a1f2e', border: '1px solid #333' }}
              formatter={(value) => typeof value === 'number' && value > 100 ? `$${value.toLocaleString()}` : value.toFixed(2)}
            />
            <Legend />
            <Bar yAxisId="left" dataKey="rsi" fill="#f59e0b" opacity={0.3} name="RSI" />
            <Line yAxisId="left" type="monotone" dataKey="price" stroke="#f7931a" name="Price" strokeWidth={2} />
            <Line yAxisId="left" type="monotone" dataKey="ema9" stroke="#10b981" name="EMA 9" strokeWidth={1} />
            <Line yAxisId="left" type="monotone" dataKey="ema21" stroke="#3b82f6" name="EMA 21" strokeWidth={1} />
            <Line yAxisId="left" type="monotone" dataKey="ema50" stroke="#ef4444" name="EMA 50" strokeWidth={1} />
          </ComposedChart>
        </ResponsiveContainer>
      </div>

      {/* Indicators */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '24px', marginBottom: '24px' }}>
        <div className="card">
          <h4 style={{ fontSize: '14px', fontWeight: '600', color: 'var(--text-gray-400)', marginBottom: '16px' }}>RSI (14)</h4>
          <p style={{ fontSize: '36px', fontWeight: 'bold', color: 'var(--color-primary)', marginBottom: '8px' }}>70</p>
          <div style={{ width: '100%', backgroundColor: 'var(--bg-dark-lighter)', borderRadius: '9999px', height: '8px' }}>
            <div style={{ width: '70%', backgroundColor: 'var(--color-primary)', borderRadius: '9999px', height: '8px' }} />
          </div>
          <p style={{ fontSize: '12px', color: 'var(--color-warning)', marginTop: '8px' }}>⚠️ Overbought (&gt;70)</p>
        </div>

        <div className="card">
          <h4 style={{ fontSize: '14px', fontWeight: '600', color: 'var(--text-gray-400)', marginBottom: '16px' }}>MACD</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <div>
              <p style={{ fontSize: '12px', color: 'var(--text-gray-400)' }}>MACD Line</p>
              <p style={{ fontSize: '24px', fontWeight: 'bold', color: 'var(--color-success)' }}>+245</p>
            </div>
            <div>
              <p style={{ fontSize: '12px', color: 'var(--text-gray-400)' }}>Signal Line</p>
              <p style={{ fontSize: '24px', fontWeight: 'bold' }}>+185</p>
            </div>
          </div>
          <p style={{ fontSize: '12px', color: 'var(--color-success)', marginTop: '8px' }}>✓ Bullish</p>
        </div>

        <div className="card">
          <h4 style={{ fontSize: '14px', fontWeight: '600', color: 'var(--text-gray-400)', marginBottom: '16px' }}>Bollinger Bands</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '14px' }}>
            {[['Upper:', '$67,800'], ['Middle:', '$67,500'], ['Lower:', '$67,200']].map(([label, val]) => (
              <div key={label} style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>{label}</span><span style={{ fontWeight: '600' }}>{val}</span>
              </div>
            ))}
          </div>
          <p style={{ fontSize: '12px', color: 'var(--color-info)', marginTop: '8px' }}>Near upper band</p>
        </div>
      </div>

      {/* Trend Analysis */}
      <div className="card">
        <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>Trend Analysis</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '16px', backgroundColor: 'var(--bg-dark-lighter)', borderRadius: '8px' }}>
            <div>
              <p style={{ color: 'var(--text-gray-400)', fontSize: '14px' }}>Current Trend</p>
              <p style={{ fontSize: '20px', fontWeight: '600', color: 'var(--color-success)' }}>STRONG UP ⬆️</p>
            </div>
            <div style={{ textAlign: 'right' }}>
              <p style={{ color: 'var(--text-gray-400)', fontSize: '14px' }}>Strength Score</p>
              <p style={{ fontSize: '30px', fontWeight: 'bold', color: 'var(--color-primary)' }}>82/100</p>
            </div>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            {[
              ['EMA Alignment', 'Bullish ✓', 'var(--color-success)'],
              ['Volume', 'High 📈', 'var(--color-info)'],
              ['Momentum', 'Positive', 'var(--color-success)'],
              ['Support', '$67,200', 'inherit'],
            ].map(([label, val, color]) => (
              <div key={label} style={{ padding: '12px', backgroundColor: 'var(--bg-dark-lighter)', borderRadius: '8px' }}>
                <p style={{ fontSize: '12px', color: 'var(--text-gray-400)', marginBottom: '4px' }}>{label}</p>
                <p style={{ fontSize: '14px', fontWeight: '600', color }}>{val}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div style={{ marginTop: '24px', padding: '16px', backgroundColor: 'rgba(16,185,129,0.1)', border: '1px solid rgba(16,185,129,0.3)', borderRadius: '8px' }}>
        <p style={{ fontSize: '14px', color: 'var(--text-gray)' }}>
          <strong style={{ color: 'var(--color-success)' }}>✓ BUY Signal:</strong> Price above EMA9/21, RSI in confirmation zone, volume supports move.
          Target: $68,500 | Stop: $67,000
        </p>
      </div>
    </Layout>
  );
}
