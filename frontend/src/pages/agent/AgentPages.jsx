import {useEffect,useState} from 'react';
import {useNavigate} from 'react-router-dom';
import Layout from '../../components/Layout';
import Table from '../../components/Table';
import {get} from '../../services/api';
const user=()=>JSON.parse(localStorage.getItem('user')||'{}');

function Page({title,path,help}){
  const [rows,setRows]=useState([]); const [err,setErr]=useState('');
  useEffect(()=>{let mounted=true; async function load(){try{const id=user().agent_id;if(!id){setErr('Agent profile is not linked. Use a linked Agent account.');return} const r=await get(path(id)); if(mounted)setRows(Array.isArray(r)?r:[r]);}catch(e){setErr(e.message)}} load(); return()=>{mounted=false}},[path]);
  return <Layout><div className="pageHead"><div><p className="eyebrow">Agent Workspace</p><h1>{title}</h1><p className="muted">{help}</p></div></div>{err&&<p className="error">{err}</p>}<Table rows={rows}/></Layout>
}

function AgentDealMapPreview(){
  const [rows,setRows]=useState([]);
  const [err,setErr]=useState('');
  const aid=user().agent_id;
  async function load(){
    try{
      if(!aid){setErr('Agent profile not linked.');return}
      setRows(await get(`/agent/${aid}/deal-map`));
      setErr('');
    }catch(e){setErr(e.message)}
  }
  useEffect(()=>{load()},[]);
  return <div className="card dashboardDealMap">
    <div className="toolbar"><div><p className="eyebrow">Live Customer-Agent-Flat Map</p><h2>Deal Map</h2><p className="muted">Your assigned customers, flats, payments and EMI progress from MySQL.</p></div><button className="btn gray" onClick={load}>Refresh</button></div>
    {err&&<p className="error">{err}</p>}
    <div className="dealGrid compactDealGrid">{rows.slice(0,6).map(r=>{const pct = r.total_emis ? Math.round((Number(r.paid_emis||0)/Number(r.total_emis))*100) : 0; return <div className="dealMiniCard" key={r.booking_id}>
      <div className="dealTop"><span className="badge">{r.booking_status}</span><b>Booking #{r.booking_id}</b></div>
      <h3>{r.customer_name} → {r.property_type}</h3>
      <p className="muted">{r.project_name}, {r.location}</p>
      <div className="mapChain"><span>Customer</span><b>{r.customer_name}</b><span>Contact</span><b>{r.customer_phone}</b><span>Flat Value</span><b>₹{Number(r.booking_amount||0).toLocaleString('en-IN')}</b></div>
      <div className="progress"><div style={{width:`${pct}%`}}></div></div><p className="mini">Payment/EMI progress: {pct}% · Paid ₹{Number(r.amount_paid||0).toLocaleString('en-IN')}</p>
    </div>})}</div>
    {!rows.length && <div className="empty">No assigned deals yet.</div>}
  </div>
}

export function AgentDashboard(){
  const navigate=useNavigate();
  const [d,setD]=useState({});
  useEffect(()=>{let mounted=true; async function load(){const id=user().agent_id;if(!id)return; const data=await get(`/agent/${id}/dashboard`); if(mounted)setD(data)} load(); return()=>{mounted=false}},[]);
  return <Layout>
    <div className="hero agentHero"><div><p className="eyebrow">Agent Dashboard</p><h1>Assigned Sales Overview</h1><p className="muted">Track assigned customers, bookings, property deals and commission.</p></div><div className="heroBadge">Agent ID: {user().agent_id || 'Not linked'}</div></div>
    <div className="grid statGrid">
      <button type="button" className="card statCard clickableCard" data-icon="📘" onClick={()=>navigate('/agent/bookings')}><p className="muted">Assigned Bookings</p><div className="stat">{d.bookings ?? 0}</div><span className="mini">Open my bookings</span></button>
      <button type="button" className="card statCard clickableCard" data-icon="👥" onClick={()=>navigate('/agent/customers')}><p className="muted">Assigned Customers</p><div className="stat">{d.customers ?? 0}</div><span className="mini">Open customer contacts</span></button>
      <button type="button" className="card statCard clickableCard" data-icon="🗺️" onClick={()=>navigate('/agent/deal-map')}><p className="muted">Booking Value</p><div className="stat">₹{Number(d.total_amount ?? 0).toLocaleString('en-IN')}</div><span className="mini">Open deal map</span></button>
      <button type="button" className="card statCard clickableCard" data-icon="₹" onClick={()=>navigate('/agent/payments')}><p className="muted">Commission Estimate</p><div className="stat">₹{Number(d.commission ?? 0).toLocaleString('en-IN')}</div><span className="mini">Open payments overview</span></button>
    </div>
    <AgentDealMapPreview />
  </Layout>
}

export function AgentDealMap(){
  const [rows,setRows]=useState([]); const [err,setErr]=useState(''); const aid=user().agent_id;
  useEffect(()=>{async function load(){try{if(!aid){setErr('Agent profile not linked.');return} setRows(await get(`/agent/${aid}/deal-map`));}catch(e){setErr(e.message)}} load()},[]);
  return <Layout><div className="pageHead"><div><p className="eyebrow">Customer-Agent-Flat Mapping</p><h1>Deal Map</h1><p className="muted">Every card maps one customer to one flat handled by this agent.</p></div></div>{err&&<p className="error">{err}</p>}
    <div className="dealGrid">{rows.map(r=>{const pct = r.total_emis ? Math.round((Number(r.paid_emis||0)/Number(r.total_emis))*100) : 0; return <div className="card dealCard" key={r.booking_id}>
      <span className="badge">{r.booking_status}</span><h2>{r.customer_name} → {r.property_type}</h2><p className="muted">{r.project_name}, {r.location}</p>
      <div className="dealLine"><span>Customer Contact</span><b>{r.customer_phone}</b></div>
      <div className="dealLine"><span>Booking Value</span><b>₹{Number(r.booking_amount||0).toLocaleString('en-IN')}</b></div>
      <div className="dealLine"><span>Amount Paid</span><b>₹{Number(r.amount_paid||0).toLocaleString('en-IN')}</b></div>
      <div className="progress"><div style={{width:`${pct}%`}}></div></div><p className="mini">EMI progress: {pct}%</p>
    </div>})}</div>{!rows.length && <div className="card empty">No assigned deals yet.</div>}
  </Layout>
}

export const AgentCustomers=()=> <Page title="My Customers" help="Customers connected to your assigned bookings, including contact details." path={id=>`/agent/${id}/customers`}/>;
export const AgentBookings=()=> <Page title="My Bookings" help="Only bookings where Booking.agent_id matches the logged-in agent." path={id=>`/agent/${id}/bookings`}/>;
export const AgentProperties=()=> <Page title="Property Catalog" help="Property list for helping customers choose available units." path={id=>`/agent/${id}/properties`}/>;
export const AgentPayments=()=> <Page title="Payments Overview" help="Payments connected to your assigned bookings." path={id=>`/agent/${id}/payments`}/>;
