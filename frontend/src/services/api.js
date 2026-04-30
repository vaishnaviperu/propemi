const BASE = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';
export async function api(path, opts={}){const res=await fetch(BASE+path,{headers:{'Content-Type':'application/json'},...opts});const data=await res.json().catch(()=>({}));if(!res.ok)throw new Error(data.error||'API error');return data}
export const get=p=>api(p);export const post=(p,b)=>api(p,{method:'POST',body:JSON.stringify(b)});export const put=(p,b)=>api(p,{method:'PUT',body:JSON.stringify(b)});export const del=p=>api(p,{method:'DELETE'});
