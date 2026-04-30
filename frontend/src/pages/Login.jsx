import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Building2, Lock, UserRound, CheckCircle2 } from 'lucide-react';
import { post } from '../services/api';

export default function Login() {
  const nav = useNavigate();
  const [form, setForm] = useState({ username: 'admin', password: 'admin123' });
  const [err, setErr] = useState('');

  async function submit(e) {
    e.preventDefault();
    try {
      const u = await post('/login', form);
      localStorage.setItem('user', JSON.stringify(u));
      nav(u.role === 'ADMIN' ? '/admin' : u.role === 'CUSTOMER' ? '/customer' : '/agent');
    } catch (e) {
      setErr(e.message);
    }
  }

  return <div className="authSplit">
    <section className="authLeft">
      <div className="authBrand"><span><Building2 size={24}/></span><b>PropEMI</b></div>
      <div className="authCopy">
        <h1>Real Estate<br/>Finance Portal</h1>
        <p>Manage properties, bookings, loans and EMI schedules in one unified dashboard.</p>
        <ul>
          <li><CheckCircle2 size={16}/> End-to-end booking management</li>
          <li><CheckCircle2 size={16}/> Automated EMI scheduling</li>
          <li><CheckCircle2 size={16}/> Revenue analytics & reports</li>
        </ul>
      </div>
      <p className="authFooter">DBMS Mini Project · SRM Institute 2025</p>
    </section>

    <section className="authRight">
      <form className="loginPanel" onSubmit={submit}>
        <h2>Sign in</h2>
        <p>Enter your credentials to access the dashboard</p>
        {err && <div className="errorBox">{err}</div>}
        <label>Username</label>
        <div className="field"><UserRound size={17}/><input value={form.username} onChange={e=>setForm({...form, username:e.target.value})}/></div>
        <label>Password</label>
        <div className="field"><Lock size={17}/><input type="password" value={form.password} onChange={e=>setForm({...form, password:e.target.value})}/></div>
        <button className="primaryBtn">Sign in</button>
        <div className="demoBox">
          <b>Demo credentials</b>
          <p><code>admin</code> / <code>admin123</code> — Admin</p>
          <p><code>cust01</code> / <code>pass01</code> — Customer</p>
          <p><code>agent02</code> / <code>agent02</code> — Agent</p>
        </div>
      </form>
    </section>
  </div>
}
