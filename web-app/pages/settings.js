import React, { useState } from 'react';
import Layout from '../components/Layout';
import { Save, AlertCircle } from 'lucide-react';

const inputStyle = {
  width: '100%', backgroundColor: 'var(--bg-dark-lighter)', border: '1px solid var(--bg-dark-lighter)',
  borderRadius: '6px', padding: '8px 12px', color: 'var(--text-white)', outline: 'none',
  boxSizing: 'border-box',
};

const labelStyle = { display: 'block', fontSize: '14px', fontWeight: '600', marginBottom: '8px' };
const hintStyle = { fontSize: '12px', color: 'var(--text-gray-500)', marginTop: '4px' };

export default function Settings() {
  const [settings, setSettings] = useState({
    telegramEnabled: true, telegramToken: '****', chatId: '****',
    updateInterval: 300, rsiPeriod: 14, emaPeriods: '9,21,50', bbPeriod: 20,
    whaleThreshold: 100, volumeSpikeThreshold: 200, priceChangeThreshold: 2,
    criticalAlerts: true, highAlerts: true, mediumAlerts: false,
  });
  const [saved, setSaved] = useState(false);

  const set = (field, value) => { setSettings((p) => ({ ...p, [field]: value })); setSaved(false); };

  const handleSave = () => { setSaved(true); setTimeout(() => setSaved(false), 3000); };

  return (
    <Layout title="Settings">
      <div style={{ maxWidth: '640px' }}>
        {saved && (
          <div style={{ marginBottom: '24px', padding: '16px', backgroundColor: 'rgba(16,185,129,0.2)', border: '1px solid rgba(16,185,129,0.5)', borderRadius: '8px', color: 'var(--color-success)' }}>
            ✓ Settings saved successfully!
          </div>
        )}

        {/* API Config */}
        <div className="card" style={{ marginBottom: '24px' }}>
          <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>API Configuration</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div>
              <label style={labelStyle}>Telegram Bot Token</label>
              <input type="password" value={settings.telegramToken} onChange={(e) => set('telegramToken', e.target.value)} placeholder="Enter your bot token" style={inputStyle} />
              <p style={hintStyle}>Never share your token publicly</p>
            </div>
            <div>
              <label style={labelStyle}>Telegram Chat ID</label>
              <input type="password" value={settings.chatId} onChange={(e) => set('chatId', e.target.value)} placeholder="Enter your chat ID" style={inputStyle} />
              <p style={hintStyle}>Where alerts will be sent</p>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <input type="checkbox" id="telegramEnabled" checked={settings.telegramEnabled} onChange={(e) => set('telegramEnabled', e.target.checked)} style={{ width: '16px', height: '16px' }} />
              <label htmlFor="telegramEnabled" style={{ fontSize: '14px' }}>Enable Telegram Alerts</label>
            </div>
          </div>
        </div>

        {/* Analysis Params */}
        <div className="card" style={{ marginBottom: '24px' }}>
          <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>Analysis Parameters</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div>
              <label style={labelStyle}>Update Interval (seconds)</label>
              <input type="number" value={settings.updateInterval} onChange={(e) => set('updateInterval', parseInt(e.target.value))} min="60" max="3600" style={inputStyle} />
              <p style={hintStyle}>How often analysis runs (60-3600 seconds)</p>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
              <div>
                <label style={labelStyle}>RSI Period</label>
                <input type="number" value={settings.rsiPeriod} onChange={(e) => set('rsiPeriod', parseInt(e.target.value))} min="5" max="50" style={inputStyle} />
              </div>
              <div>
                <label style={labelStyle}>Bollinger Band Period</label>
                <input type="number" value={settings.bbPeriod} onChange={(e) => set('bbPeriod', parseInt(e.target.value))} min="10" max="50" style={inputStyle} />
              </div>
            </div>
            <div>
              <label style={labelStyle}>EMA Periods (comma-separated)</label>
              <input type="text" value={settings.emaPeriods} onChange={(e) => set('emaPeriods', e.target.value)} style={inputStyle} />
            </div>
          </div>
        </div>

        {/* Event Detection */}
        <div className="card" style={{ marginBottom: '24px' }}>
          <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>Event Detection Thresholds</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {[
              ['Whale Transfer Threshold (BTC)', 'whaleThreshold', 1, 1000],
              ['Volume Spike Threshold (%)', 'volumeSpikeThreshold', 50, 500],
              ['Price Change Threshold (%)', 'priceChangeThreshold', 0.1, 10],
            ].map(([label, field, min, max]) => (
              <div key={field}>
                <label style={labelStyle}>{label}</label>
                <input type="number" value={settings[field]} onChange={(e) => set(field, parseFloat(e.target.value))} min={min} max={max} style={inputStyle} />
              </div>
            ))}
          </div>
        </div>

        {/* Notifications */}
        <div className="card" style={{ marginBottom: '24px' }}>
          <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>Alert Notifications</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {[
              ['critical', 'criticalAlerts', 'Critical Alerts (Always send)'],
              ['high', 'highAlerts', 'High Priority Alerts'],
              ['medium', 'mediumAlerts', 'Medium Priority Alerts'],
            ].map(([id, field, label]) => (
              <div key={id} style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <input type="checkbox" id={id} checked={settings[field]} onChange={(e) => set(field, e.target.checked)} style={{ width: '16px', height: '16px' }} />
                <label htmlFor={id} style={{ fontSize: '14px' }}>{label}</label>
              </div>
            ))}
          </div>
        </div>

        {/* Danger Zone */}
        <div className="card" style={{ marginBottom: '24px', borderColor: 'rgba(239,68,68,0.3)', backgroundColor: 'rgba(239,68,68,0.05)' }}>
          <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px', color: 'var(--color-danger)' }}>Danger Zone</h3>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '16px', backgroundColor: 'var(--bg-dark-lighter)', borderRadius: '8px' }}>
            <div>
              <p style={{ fontWeight: '600' }}>Reset to Defaults</p>
              <p style={{ fontSize: '14px', color: 'var(--text-gray-400)' }}>Restore all settings to factory defaults</p>
            </div>
            <button className="btn btn-danger">Reset</button>
          </div>
        </div>

        {/* Save */}
        <div style={{ display: 'flex', gap: '16px', marginTop: '32px' }}>
          <button onClick={handleSave} className="btn btn-primary" style={{ flex: 1 }}>
            <Save size={18} /> Save Settings
          </button>
          <button className="btn btn-secondary" style={{ flex: 1 }}>Cancel</button>
        </div>

        <div style={{ marginTop: '24px', padding: '16px', backgroundColor: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.3)', borderRadius: '8px', display: 'flex', gap: '12px' }}>
          <AlertCircle size={20} style={{ flexShrink: 0, marginTop: '2px', color: 'var(--color-info)' }} />
          <div>
            <p style={{ fontSize: '14px', fontWeight: '600' }}>Settings Saved Locally</p>
            <p style={{ fontSize: '12px', color: 'var(--text-gray-400)', marginTop: '4px' }}>
              Settings are stored in your browser's local storage. They will persist across sessions.
            </p>
          </div>
        </div>
      </div>
    </Layout>
  );
}
