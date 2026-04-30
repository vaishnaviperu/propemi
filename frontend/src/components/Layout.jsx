import { NavLink, useNavigate } from 'react-router-dom';
import { useEffect, useState } from 'react';
import { get } from '../services/api';
import {
  Building2, LayoutDashboard, Users, UserRound, Trophy, Home, BookOpen, CreditCard,
  CalendarDays, FileText, ScrollText, LogOut, Search, Bell, Sun, Moon, Heart, IndianRupee, Network
} from 'lucide-react';

const iconMap = {
  Dashboard: LayoutDashboard,
  Customers: Users,
  Agents: UserRound,
  Performance: Trophy,
  Projects: Building2,
  Properties: Home,
  Bookings: BookOpen,
  Loans: CreditCard,
  EMI: CalendarDays,
  Payments: CreditCard,
  Cancellations: ScrollText,
  Documents: FileText,
  Reports: ScrollText,
  'Property Images': FileText,
  'Deal Map': Network,
  'My Profile': UserRound,
  'Available Properties': Home,
  'Interested Properties': Heart,
  'My Bookings': BookOpen,
  'My Loans': CreditCard,
  'My EMI': CalendarDays,
  'My Payments': CreditCard,
  'My Customers': Users,
  'Payments Overview': IndianRupee,
};

export default function Layout({ children }) {
  const nav = useNavigate();
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  const [theme, setTheme] = useState(() => localStorage.getItem('propemi_theme') || (user.role === 'ADMIN' ? 'light' : 'dark'));
  const [showAlerts, setShowAlerts] = useState(false);
  const logout = () => { localStorage.removeItem('user'); nav('/'); };

  useEffect(() => {
    localStorage.setItem('propemi_theme', theme);
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const toggleTheme = () => setTheme(t => (t === 'dark' ? 'light' : 'dark'));

  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    let active = true;
    async function loadAlerts() {
      try {
        const id = user.role === 'CUSTOMER' ? user.customer_id : user.role === 'AGENT' ? user.agent_id : (user.user_id || 0);
        if (!user.role) return;
        const data = await get(`/notifications/${user.role}/${id || 0}`);
        if (active) setAlerts(Array.isArray(data) ? data : []);
      } catch {
        if (active) setAlerts([
          { title: 'Notification service', text: 'Could not load live notification values from MySQL.' }
        ]);
      }
    }
    loadAlerts();
    return () => { active = false; };
  }, [user.role, user.customer_id, user.agent_id, user.user_id]);

  const links = {
    ADMIN: {
      OVERVIEW: [['/admin', 'Dashboard']],
      PEOPLE: [['/admin/customers', 'Customers'], ['/admin/agents', 'Agents'], ['/admin/performance', 'Performance'], ['/admin/deal-map', 'Deal Map']],
      INVENTORY: [['/admin/projects', 'Projects'], ['/admin/properties', 'Properties'], ['/admin/property-images', 'Property Images']],
      TRANSACTIONS: [['/admin/bookings', 'Bookings'], ['/admin/loans', 'Loans'], ['/admin/emis', 'EMI'], ['/admin/payments', 'Payments']],
      RECORDS: [['/admin/cancellations', 'Cancellations'], ['/admin/documents', 'Documents'], ['/admin/reports', 'Reports']],
    },
    CUSTOMER: {
      OVERVIEW: [['/customer', 'Dashboard'], ['/customer/profile', 'My Profile']],
      EXPLORE: [['/customer/properties', 'Available Properties'], ['/customer/interested', 'Interested Properties']],
      'MY ACCOUNT': [['/customer/bookings', 'My Bookings'], ['/customer/loans', 'My Loans'], ['/customer/emis', 'My EMI'], ['/customer/payments', 'My Payments']],
    },
    AGENT: {
      OVERVIEW: [['/agent', 'Dashboard']],
      WORKSPACE: [['/agent/customers', 'My Customers'], ['/agent/bookings', 'My Bookings'], ['/agent/deal-map', 'Deal Map'], ['/agent/properties', 'Properties'], ['/agent/payments', 'Payments Overview']],
    },
  };

  const roleClass = theme === 'dark' ? 'customer-theme dark-theme' : 'light-theme';
  const initials = (user.username || 'U').slice(0, 2).toUpperCase();
  const currentTitle = location.pathname.split('/').filter(Boolean).pop()?.replace('-', ' ') || 'Dashboard';
  const title = currentTitle === 'admin' || currentTitle === 'customer' || currentTitle === 'agent'
    ? 'Dashboard'
    : currentTitle.charAt(0).toUpperCase() + currentTitle.slice(1);

  return (
    <div className={`app ${roleClass}`}>
      <aside className="side">
        <div className="brand">
          <span className="brandMark"><Building2 size={22} /></span>
          <span><strong>PropEMI</strong><small>Real Estate Portal</small></span>
        </div>
        <nav className="nav">
          {Object.entries(links[user.role] || {}).map(([section, items]) => (
            <div className="navSection" key={section}>
              <p>{section}</p>
              {items.map(([to, label]) => {
                const Icon = iconMap[label] || LayoutDashboard;
                return <NavLink key={to} to={to} end>
                  <Icon size={18} />
                  <span>{label}</span>
                </NavLink>;
              })}
            </div>
          ))}
        </nav>
        <div className="sideFoot">SRM Institute · DBMS 2025</div>
      </aside>
      <main className="main">
        <header className="top">
          <h2>{title}</h2>
          <div className="topRight">
            {user.role === 'ADMIN' && <div className="searchBox"><Search size={18}/><input placeholder="Search customers, properties, bookings..." /></div>}
            <button className="iconBtn" onClick={toggleTheme} title={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}>{theme === 'dark' ? <Sun size={18}/> : <Moon size={18}/>}</button>
            <div className="notifWrap">
              <button className="iconBtn" onClick={() => setShowAlerts(v => !v)} title="Notifications"><Bell size={18}/>{alerts.length > 0 && <em className="notifDot">{alerts.length}</em>}</button>
              {showAlerts && <div className="notifPanel">
                <h3>Notifications</h3>
                {alerts.map((a, i) => <div className="notifItem" key={i}><b>{a.title}</b><span>{a.text}</span></div>)}
              </div>}
            </div>
            <div className="userChip"><span>{initials}</span><div><b>{user.username}</b><small>{user.role}</small></div></div>
            <button className="logoutBtn" onClick={logout} title="Logout"><LogOut size={18}/></button>
          </div>
        </header>
        <section className="content">{children}</section>
      </main>
    </div>
  );
}
