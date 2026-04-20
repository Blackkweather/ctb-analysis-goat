import React, { useState } from 'react';
import Link from 'next/link';
import { Menu, X, TrendingUp, Activity, AlertCircle, Settings } from 'lucide-react';

const s = {
  app: { display: 'flex', height: '100vh', backgroundColor: 'var(--bg-dark)' },
  sidebar: (open) => ({
    width: open ? '240px' : '72px',
    backgroundColor: 'var(--bg-dark-light)',
    borderRight: '1px solid var(--bg-dark-lighter)',
    transition: 'width 0.3s',
    display: 'flex',
    flexDirection: 'column',
    overflow: 'hidden',
  }),
  sidebarHeader: {
    padding: '16px',
    borderBottom: '1px solid var(--bg-dark-lighter)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  logo: { fontSize: '20px', fontWeight: 'bold', color: 'var(--color-primary)', whiteSpace: 'nowrap' },
  toggleBtn: {
    padding: '8px', background: 'none', border: 'none', color: 'var(--text-white)',
    cursor: 'pointer', borderRadius: '6px',
  },
  nav: { flex: 1, padding: '16px', display: 'flex', flexDirection: 'column', gap: '8px' },
  navLink: {
    display: 'flex', alignItems: 'center', gap: '12px', padding: '10px 12px',
    borderRadius: '8px', color: 'var(--text-gray)', textDecoration: 'none',
    transition: 'background 0.2s', whiteSpace: 'nowrap',
  },
  sidebarFooter: {
    padding: '16px', borderTop: '1px solid var(--bg-dark-lighter)',
    fontSize: '12px', color: 'var(--text-gray-500)', textAlign: 'center',
  },
  main: { flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' },
  header: {
    backgroundColor: 'var(--bg-dark-light)', borderBottom: '1px solid var(--bg-dark-lighter)',
    padding: '16px 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between',
  },
  headerTitle: { fontSize: '24px', fontWeight: 'bold', color: 'var(--text-white)' },
  avatar: {
    width: '40px', height: '40px', borderRadius: '50%',
    background: 'linear-gradient(to right, var(--color-primary), #ea580c)',
    display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold',
  },
  content: { flex: 1, overflowY: 'auto' },
  contentInner: { maxWidth: '80rem', margin: '0 auto', padding: '24px 16px' },
};

const navItems = [
  { href: '/', label: 'Dashboard', icon: TrendingUp },
  { href: '/analysis', label: 'Technical Analysis', icon: Activity },
  { href: '/events', label: 'Events & Alerts', icon: AlertCircle },
  { href: '/settings', label: 'Settings', icon: Settings },
];

const Layout = ({ children, title }) => {
  const [open, setOpen] = useState(true);

  return (
    <div style={s.app}>
      <aside style={s.sidebar(open)}>
        <div style={s.sidebarHeader}>
          {open && <h1 style={s.logo}>BTC Elite</h1>}
          <button style={s.toggleBtn} onClick={() => setOpen(!open)}>
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
        <nav style={s.nav}>
          {navItems.map(({ href, label, icon: Icon }) => (
            <Link key={href} href={href} style={s.navLink}>
              <Icon size={20} />
              {open && <span>{label}</span>}
            </Link>
          ))}
        </nav>
        <div style={s.sidebarFooter}>{open && <p>v1.0.0</p>}</div>
      </aside>

      <main style={s.main}>
        <header style={s.header}>
          <h2 style={s.headerTitle}>{title || 'Dashboard'}</h2>
          <div style={s.avatar}>₿</div>
        </header>
        <div style={s.content}>
          <div style={s.contentInner}>{children}</div>
        </div>
      </main>
    </div>
  );
};

export default Layout;
