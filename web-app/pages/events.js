import React, { useState } from 'react';
import Layout from '../components/Layout';
import { AlertTriangle, TrendingUp, MessageSquare, Zap } from 'lucide-react';

const mockEvents = [
  { id: 1, type: 'whale', title: 'Whale Transfer Detected', description: '150M BTC moved to exchange wallet', severity: 'HIGH', source: 'Blockchain.com', time: '2 minutes ago', icon: Zap },
  { id: 2, type: 'news', title: 'Bitcoin Breaks $67K', description: 'Major news outlets covering Bitcoin price milestone', severity: 'MEDIUM', source: 'CryptoPanic', time: '5 minutes ago', icon: TrendingUp },
  { id: 3, type: 'social', title: 'Social Sentiment Spike', description: '+423 bullish tweets, sentiment ratio 2.38:1', severity: 'MEDIUM', source: 'Twitter / Reddit', time: '8 minutes ago', icon: MessageSquare },
  { id: 4, type: 'technical', title: 'Volume Spike Detected', description: '24h volume up 180% from average', severity: 'HIGH', source: 'Binance', time: '12 minutes ago', icon: AlertTriangle },
];

const severityStyle = (severity) => {
  const map = {
    CRITICAL: { bg: 'rgba(239,68,68,0.1)', border: 'rgba(239,68,68,0.4)', color: 'var(--color-danger)' },
    HIGH: { bg: 'rgba(245,158,11,0.1)', border: 'rgba(245,158,11,0.4)', color: 'var(--color-warning)' },
    MEDIUM: { bg: 'rgba(59,130,246,0.1)', border: 'rgba(59,130,246,0.4)', color: 'var(--color-info)' },
  };
  return map[severity] || { bg: 'rgba(107,114,128,0.1)', border: 'rgba(107,114,128,0.4)', color: 'var(--text-gray-400)' };
};

const filters = [
  { id: 'all', label: 'All Events' }, { id: 'whale', label: 'Whale Activity' },
  { id: 'news', label: 'News' }, { id: 'social', label: 'Social' }, { id: 'technical', label: 'Technical' },
];

const stats = [
  { label: 'Total Events (24h)', value: '847', sub: 'Last 24 hours', color: 'inherit' },
  { label: 'Critical Events', value: '12', sub: 'Requires action', color: 'var(--color-danger)' },
  { label: 'Whale Transfers', value: '34', sub: 'To/from exchange', color: 'var(--color-warning)' },
  { label: 'Avg Event Frequency', value: '1 / 1.7m', sub: 'Events per minute', color: 'var(--color-info)' },
];

export default function Events() {
  const [filter, setFilter] = useState('all');
  const [events] = useState(mockEvents);

  const filteredEvents = filter === 'all' ? events : events.filter((e) => e.type === filter);

  return (
    <Layout title="Events & Alerts">
      <div style={{ display: 'flex', gap: '8px', marginBottom: '24px', flexWrap: 'wrap' }}>
        {filters.map((f) => (
          <button key={f.id} onClick={() => setFilter(f.id)} className={filter === f.id ? 'btn btn-primary' : 'btn btn-secondary'}>
            {f.label}
          </button>
        ))}
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
        {filteredEvents.length > 0 ? filteredEvents.map((event) => {
          const { bg, border, color } = severityStyle(event.severity);
          const Icon = event.icon;
          return (
            <div key={event.id} className="card-hover" style={{ borderLeft: `4px solid ${border}`, backgroundColor: bg }}>
              <div style={{ display: 'flex', gap: '16px' }}>
                <div style={{ flexShrink: 0, paddingTop: '4px', color }}><Icon size={24} /></div>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '8px' }}>
                    <div>
                      <h4 style={{ fontWeight: '600', color: 'var(--text-white)' }}>{event.title}</h4>
                      <p style={{ fontSize: '14px', color: 'var(--text-gray-400)', marginTop: '4px' }}>{event.description}</p>
                    </div>
                    <span className="badge" style={{ color, backgroundColor: bg, border: `1px solid ${border}` }}>{event.severity}</span>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', color: 'var(--text-gray-500)', marginTop: '12px' }}>
                    <span>{event.source}</span>
                    <span>{event.time}</span>
                  </div>
                </div>
              </div>
            </div>
          );
        }) : (
          <div className="card" style={{ textAlign: 'center', padding: '32px' }}>
            <p style={{ color: 'var(--text-gray-400)' }}>No events found</p>
          </div>
        )}
      </div>

      <div className="grid-cols-responsive" style={{ marginTop: '32px' }}>
        {stats.map(({ label, value, sub, color }) => (
          <div key={label} className="card">
            <p style={{ color: 'var(--text-gray-400)', fontSize: '14px' }}>{label}</p>
            <p style={{ fontSize: '30px', fontWeight: 'bold', marginTop: '8px', color }}>{value}</p>
            <p style={{ fontSize: '12px', color: 'var(--text-gray-500)', marginTop: '8px' }}>{sub}</p>
          </div>
        ))}
      </div>

      <div className="card" style={{ marginTop: '32px' }}>
        <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>Event Patterns Detected</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {[
            ['Whale to Exchange Cascade (4 events in 15 min)', '⚠️ Watch', 'badge-warning'],
            ['Social Sentiment Spike Detected', 'ℹ️ Monitor', 'badge-info'],
            ['News Volume 45% Above Average', 'ℹ️ Monitor', 'badge-info'],
          ].map(([text, badge, cls]) => (
            <div key={text} style={{ padding: '12px', backgroundColor: 'var(--bg-dark-lighter)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <span style={{ fontSize: '14px' }}>{text}</span>
              <span className={`badge ${cls}`}>{badge}</span>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  );
}
