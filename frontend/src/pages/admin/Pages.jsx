import Layout from '../../components/Layout';
import CrudTable from '../../components/CrudTable';
import Table from '../../components/Table';
import { useEffect, useState } from 'react';
import { get, post, put } from '../../services/api';

function ReadOnlyPage({ title, path }) {
  const [rows, setRows] = useState([]);
  const [msg, setMsg] = useState('');
  async function load() {
    try { setRows(await get(path)); setMsg(''); }
    catch (e) { setMsg(e.message); }
  }
  useEffect(() => { load(); }, [path]);
  return <Layout><div className="toolbar"><h1>{title}</h1><button className="btn gray" onClick={load}>Refresh</button></div>{msg && <p className="error">{msg}</p>}<Table rows={rows}/></Layout>;
}

export function Customers() { return <Layout><CrudTable title="Customers" path="/customers" fields={['username', 'password', 'customer_name', 'email', 'phone', 'address']} /></Layout>; }
export function Agents() { return <Layout><CrudTable title="Agents" path="/agents" fields={['username', 'password', 'agent_name', 'phone', 'commission_rate']} /></Layout>; }
export function Projects() { return <Layout><CrudTable title="Projects" path="/projects" fields={['project_name', 'location', 'developer_name']} /></Layout>; }
export function Properties() { return <Layout><CrudTable title="Properties" path="/properties" fields={['project_id', 'property_type', 'price', 'status']} /></Layout>; }
export function Cancellations() { return <ReadOnlyPage title="Cancellations" path="/cancellations"/>; }
export function Documents() { return <ReadOnlyPage title="Documents" path="/documents"/>; }
export function PropertyImages() { return <ReadOnlyPage title="Property Images" path="/property-images"/>; }
export function Performance() { return <ReadOnlyPage title="Agent Performance" path="/performance"/>; }

export function Reports() {
  const reports = [
    ['Customer Booking Report', '/reports/customer-bookings'],
    ['Revenue Summary', '/reports/revenue'],
    ['Property Availability', '/reports/property-availability'],
    ['EMI Overview', '/reports/emi-overview'],
  ];
  const [active, setActive] = useState(reports[0]);
  const [rows, setRows] = useState([]);
  const [msg, setMsg] = useState('');
  async function load(rep = active) {
    try { setRows(await get(rep[1])); setMsg(''); }
    catch (e) { setMsg(e.message); }
  }
  useEffect(() => { load(active); }, [active]);
  return <Layout>
    <h1>Reports</h1>
    <div className="pillRow reportTabs">{reports.map(r => <button key={r[1]} className={`btn ${active[1]===r[1]?'':'gray'}`} onClick={() => setActive(r)}>{r[0]}</button>)}</div>
    {msg && <p className="error">{msg}</p>}
    <Table rows={rows}/>
  </Layout>;
}

export function Bookings() {
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState({ status: 'ACTIVE' });
  const [msg, setMsg] = useState('');

  const load = async () => { try { setRows(await get('/bookings')); setMsg(''); } catch(e){ setMsg(e.message); } };
  useEffect(() => { load(); }, []);

  async function add() { try { await post('/bookings', form); await load(); setForm({ status: 'ACTIVE' }); } catch(e){ setMsg(e.message); } }
  async function status(id, s) { if(confirm(`Change booking #${id} to ${s}?`)){ try { await put(`/bookings/${id}/status`, { status: s }); await load(); } catch(e){ setMsg(e.message); } } }

  return (
    <Layout>
      <h1>Bookings</h1>
      {msg && <p className="error">{msg}</p>}
      <div className="card formGrid">
        <input className="input" placeholder="customer_id" value={form.customer_id||''} onChange={(e) => setForm({ ...form, customer_id: e.target.value })} />
        <input className="input" placeholder="property_id" value={form.property_id||''} onChange={(e) => setForm({ ...form, property_id: e.target.value })} />
        <input className="input" placeholder="agent_id" value={form.agent_id||''} onChange={(e) => setForm({ ...form, agent_id: e.target.value })} />
        <input className="input" type="date" value={form.booking_date||''} onChange={(e) => setForm({ ...form, booking_date: e.target.value })} />
        <input className="input" placeholder="booking_amount" value={form.booking_amount||''} onChange={(e) => setForm({ ...form, booking_amount: e.target.value })} />
        <button className="btn" onClick={add}>Add Booking</button>
      </div>
      <table className="table"><thead><tr><th>ID</th><th>Customer</th><th>Property</th><th>Agent</th><th>Date</th><th>Amount</th><th>Status</th><th>Actions</th></tr></thead><tbody>
        {rows.map(r => <tr key={r.booking_id}><td>{r.booking_id}</td><td>{r.customer_name}</td><td>{r.property_type}</td><td>{r.agent_name||'-'}</td><td>{String(r.booking_date||'').slice(0,16)}</td><td>{r.booking_amount}</td><td><span className="badge">{r.status}</span></td><td className="actions"><button className="btn gray" onClick={() => status(r.booking_id, 'COMPLETED')}>Complete</button><button className="btn red" onClick={() => status(r.booking_id, 'CANCELLED')}>Cancel</button></td></tr>)}
      </tbody></table>
    </Layout>
  );
}

export function Loans() { return <ReadOnlyPage title="Loans" path="/loans"/>; }

export function EMISchedule() {
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState({ status: 'UNPAID' });
  const [msg, setMsg] = useState('');
  const load = async () => { try { setRows(await get('/emis')); setMsg(''); } catch(e){ setMsg(e.message); } };
  useEffect(() => { load(); }, []);
  async function add() { try { await post('/emis', form); await load(); setForm({ status: 'UNPAID' }); } catch(e){ setMsg(e.message); } }
  async function paid(id) { if(confirm(`Mark EMI #${id} as paid?`)){ try { await put(`/emis/${id}/mark-paid`, {}); await load(); } catch(e){ setMsg(e.message); } } }
  return <Layout><h1>EMI Schedule</h1>{msg && <p className="error">{msg}</p>}<div className="card formGrid"><input className="input" placeholder="loan_id" value={form.loan_id||''} onChange={(e)=>setForm({...form,loan_id:e.target.value})}/><input className="input" type="date" value={form.due_date||''} onChange={(e)=>setForm({...form,due_date:e.target.value})}/><input className="input" placeholder="emi_amount" value={form.emi_amount||''} onChange={(e)=>setForm({...form,emi_amount:e.target.value})}/><button className="btn" onClick={add}>Add EMI</button></div><table className="table"><thead><tr><th>EMI ID</th><th>Customer</th><th>Loan ID</th><th>Due Date</th><th>Amount</th><th>Status</th><th>Action</th></tr></thead><tbody>{rows.map(r=><tr key={r.emi_id}><td>{r.emi_id}</td><td>{r.customer_name}</td><td>{r.loan_id}</td><td>{String(r.due_date||'').slice(0,16)}</td><td>{r.emi_amount}</td><td><span className="badge">{r.status}</span></td><td>{r.status==='UNPAID'&&<button className="btn" onClick={()=>paid(r.emi_id)}>Mark Paid</button>}</td></tr>)}</tbody></table></Layout>;
}

export function Payments() {
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState({ payment_type: 'BOOKING' });
  const [msg, setMsg] = useState('');
  const load = async () => { try { setRows(await get('/payments')); setMsg(''); } catch(e){ setMsg(e.message); } };
  useEffect(() => { load(); }, []);
  async function add() { try { await post('/payments', form); await load(); setForm({ payment_type: 'BOOKING' }); } catch(e){ setMsg(e.message); } }
  return <Layout><h1>Payments</h1>{msg && <p className="error">{msg}</p>}<div className="card formGrid"><input className="input" placeholder="booking_id" value={form.booking_id||''} onChange={(e)=>setForm({...form,booking_id:e.target.value})}/><input className="input" placeholder="amount" value={form.amount||''} onChange={(e)=>setForm({...form,amount:e.target.value})}/><input className="input" type="date" value={form.payment_date||''} onChange={(e)=>setForm({...form,payment_date:e.target.value})}/><select className="input" value={form.payment_type} onChange={(e)=>setForm({...form,payment_type:e.target.value})}><option>BOOKING</option><option>EMI</option></select><button className="btn" onClick={add}>Add Payment</button></div><Table rows={rows}/></Layout>;
}

export function DealMap() {
  const [rows, setRows] = useState([]);
  const [msg, setMsg] = useState('');
  async function load() { try { setRows(await get('/deal-map')); setMsg(''); } catch(e){ setMsg(e.message); } }
  useEffect(() => { load(); }, []);
  return <Layout>
    <div className="pageHead"><div><p className="eyebrow">Interactive Relationship View</p><h1>Customer • Agent • Flat Map</h1><p className="muted">Shows who is interested in or dealing with each flat, instead of only database rows.</p></div><button className="btn gray" onClick={load}>Refresh</button></div>
    {msg && <p className="error">{msg}</p>}
    <div className="dealGrid">{rows.map((r,i)=><div className="card dealCard" key={`${r.relation_type}-${r.relation_id}-${i}`}>
      <span className={`badge ${r.relation_type === 'INTERESTED' ? 'lead' : ''}`}>{r.relation_type}</span>
      <h2>{r.customer_name} → {r.property_type}</h2>
      <p className="muted">{r.project_name}, {r.location}</p>
      <div className="mapChain"><span>Customer</span><b>{r.customer_name}</b><span>Agent</span><b>{r.agent_name || 'Not assigned'}</b><span>Flat</span><b>#{r.property_id} · ₹{Number(r.price||0).toLocaleString('en-IN')}</b></div>
      <div className="dealLine"><span>Status</span><b>{r.deal_status}</b></div>
      <div className="dealLine"><span>Booking Amount</span><b>₹{Number(r.booking_amount||0).toLocaleString('en-IN')}</b></div>
    </div>)}</div>
  </Layout>;
}
