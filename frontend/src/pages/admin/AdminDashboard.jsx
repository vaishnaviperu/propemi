import {useEffect, useState} from 'react';
import {useNavigate} from 'react-router-dom';
import Layout from '../../components/Layout';
import {get} from '../../services/api';

const labels = {
  customers: {label:'Customers', icon:'👥'}, agents: {label:'Agents', icon:'🧑‍💼'}, projects: {label:'Projects', icon:'🏗️'}, properties: {label:'Properties', icon:'🏠'},
  bookings: {label:'Bookings', icon:'📘'}, loans: {label:'Loans', icon:'💳'}, emis: {label:'EMIs', icon:'📅'}, payments: {label:'Payments', icon:'₹'},
  cancellations: {label:'Cancellations', icon:'✕'}, documents: {label:'Documents', icon:'📄'}, property_images: {label:'Property Images', icon:'🖼️'}
};

function DealMapPreview(){
  const [rows,setRows]=useState([]);
  const [err,setErr]=useState('');
  async function load(){
    try{ setRows(await get('/deal-map')); setErr(''); }
    catch(e){ setErr(e.message); }
  }
  useEffect(()=>{load()},[]);
  return <div className="card dashboardDealMap">
    <div className="toolbar"><div><p className="eyebrow">Live Customer-Agent-Flat Map</p><h2>Deal Map</h2><p className="muted">Booked and interested flats mapped from live MySQL rows.</p></div><button className="btn gray" onClick={load}>Refresh</button></div>
    {err && <p className="error">{err}</p>}
    <div className="dealGrid compactDealGrid">{rows.slice(0,6).map((r,i)=><div className="dealMiniCard" key={`${r.relation_type}-${r.relation_id}-${i}`}>
      <div className="dealTop"><span className={`badge ${r.relation_type==='INTERESTED'?'lead':''}`}>{r.relation_type}</span><b>{r.deal_status}</b></div>
      <h3>{r.customer_name} → {r.property_type}</h3>
      <p className="muted">{r.project_name}, {r.location}</p>
      <div className="mapChain"><span>Customer</span><b>{r.customer_name}</b><span>Agent</span><b>{r.agent_name || 'Not assigned'}</b><span>Flat</span><b>#{r.property_id} · ₹{Number(r.price||0).toLocaleString('en-IN')}</b></div>
    </div>)}</div>
    {!rows.length && <div className="empty">No customer-flat relations yet. Mark interest or create a booking to populate this map.</div>}
  </div>
}

export default function AdminDashboard(){
  const [d,setD]=useState({});
  const navigate = useNavigate();
  const routeMap = {
    customers:'/admin/customers', agents:'/admin/agents', projects:'/admin/projects', properties:'/admin/properties',
    bookings:'/admin/bookings', loans:'/admin/loans', emis:'/admin/emis', payments:'/admin/payments',
    cancellations:'/admin/cancellations', documents:'/admin/documents', property_images:'/admin/property-images'
  };
  useEffect(()=>{ let mounted=true; async function load(){ const data=await get('/admin/dashboard'); if(mounted) setD(data);} load(); return()=>{mounted=false};},[]);
  return <Layout>
    <div className="hero">
      <div>
        <p className="eyebrow">Admin Control Center</p>
        <h1>Real Estate EMI Management</h1>
        <p className="muted">Manage users, properties, bookings, EMI schedules and customer-agent-flat relationships.</p>
      </div>
      <div className="heroBadge">Live MySQL Data</div>
    </div>
    <div className="grid statGrid">{Object.entries(labels).map(([k,item])=><button type="button" className="card statCard clickableCard" data-icon={item.icon} key={k} onClick={()=>navigate(routeMap[k] || '/admin')}><p className="muted">{item.label}</p><div className="stat">{d[k] ?? 0}</div><span className="mini">Click to open {item.label}</span></button>)}</div>
    <DealMapPreview />
  </Layout>
}
