import {useCallback, useEffect, useMemo, useState, type FormEvent} from 'react';
import { Activity, AlertTriangle, ArrowRight, CheckCircle2, ClipboardList, Cloud, FilePlus2, Gauge, LogOut, RefreshCw, ShieldCheck, TerminalSquare, UserRound, Wifi } from 'lucide-react';
import {api,BASE,nextStatus,type Audit,type Config,type Incident,type Metrics,type Order,type User} from './api';

type Tab='orders'|'incidents'|'audit';
const fmt=(value:string)=>new Date(value).toLocaleString('en-MY',{dateStyle:'medium',timeStyle:'short'});

export default function App(){
 const [token,setToken]=useState<string|null>(null);
 const [user,setUser]=useState<User|null>(null);
 const [config,setConfig]=useState<Config|null>(null);
 const [orders,setOrders]=useState<Order[]>([]);
 const [users,setUsers]=useState<User[]>([]);
 const [incidents,setIncidents]=useState<Incident[]>([]);
 const [metrics,setMetrics]=useState<Metrics|null>(null);
 const [audit,setAudit]=useState<Audit[]>([]);
 const [tab,setTab]=useState<Tab>('orders');
 const [status,setStatus]=useState('All');
 const [q,setQ]=useState('');
 const [selected,setSelected]=useState<number|null>(null);
 const [error,setError]=useState('');
 const [notice,setNotice]=useState('');
 const [busy,setBusy]=useState(false);
 const [createOpen,setCreateOpen]=useState(false);
 const [newOrder,setNewOrder]=useState({title:'',site:'Operations Centre',description:'',priority:'Medium',assigned_to:''});
 const [severity,setSeverity]=useState('Medium');const [incidentMessage,setIncidentMessage]=useState('');
 const [username,setUsername]=useState('dispatcher');const [password,setPassword]=useState('');
 const reload=useCallback(async()=>{
   if(!token||!user)return;
   const calls:[Promise<Order[]>,Promise<Incident[]>]=[api<Order[]>('/api/work-orders',token),api<Incident[]>('/api/incidents',token)];
   try{const [os,ins]=await Promise.all(calls);setOrders(os);setIncidents(ins);
     if(user.role==='dispatcher'){
       const [us,ms,as]=await Promise.all([api<User[]>('/api/users',token),api<Metrics>('/api/metrics',token),api<Audit[]>('/api/audit',token)]);
       setUsers(us);setMetrics(ms);setAudit(as);
     }
     setError('');
   }catch(e){setError((e as Error).message)}
 },[token,user]);
 useEffect(()=>{api<Config>('/api/config').then(setConfig).catch(()=>setError(`API unavailable at ${BASE}`))},[]);
 useEffect(()=>{void reload()},[reload]);
 const filtered=useMemo(()=>orders.filter(o=>(status==='All'||o.status===status)&&(!q||`${o.title} ${o.site}`.toLowerCase().includes(q.toLowerCase()))),[orders,status,q]);
 const chosen=orders.find(o=>o.id===selected)||null;
 async function login(e:FormEvent){e.preventDefault();setBusy(true);setError('');try{
   const response=await api<{access_token:string;user:User}>('/api/login',undefined,'POST',{username,password});
   setToken(response.access_token);setUser(response.user);setPassword('');
 }catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 async function action(fn:()=>Promise<unknown>,message:string){setBusy(true);setError('');setNotice('');try{await fn();setNotice(message);await reload()}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 async function addOrder(e:FormEvent){e.preventDefault();if(!token)return;
  await action(()=>api('/api/work-orders',token,'POST',{...newOrder,assigned_to:newOrder.assigned_to?Number(newOrder.assigned_to):null}), 'Work order created');
  setCreateOpen(false);setNewOrder({title:'',site:'Operations Centre',description:'',priority:'Medium',assigned_to:''})}
 async function move(order:Order){const next=nextStatus(order.status);if(!next||!token)return;
  await action(()=>api(`/api/work-orders/${order.id}`,token,'PATCH',{status:next}),`Work order #${order.id} moved to ${next}`)}
 async function reassign(order:Order,assignment:string){if(!token)return;await action(()=>api(`/api/work-orders/${order.id}`,token,'PATCH',{assigned_to:assignment?Number(assignment):null}),`Assignment updated for #${order.id}`)}
 async function addIncident(e:FormEvent){e.preventDefault();if(!chosen||!token)return;
  await action(()=>api(`/api/work-orders/${chosen.id}/incidents`,token,'POST',{severity,message:incidentMessage}),`Incident reported for #${chosen.id}`);setIncidentMessage('')}
 return <div className="app">
   <aside className="sidebar">
     <div className="brand"><span className="brand-logo"><Activity size={22}/></span><div><strong>FIELDOPS</strong><small>TRAINING LAB</small></div></div>
     <div className="env-label">SIMULATED WORKLOAD</div>
     <div className="navigation">
       <button className={tab==='orders'?'active':''} onClick={()=>setTab('orders')}><ClipboardList size={18}/>Work orders</button>
       <button className={tab==='incidents'?'active':''} onClick={()=>setTab('incidents')}><AlertTriangle size={18}/>Incidents</button>
       {user?.role==='dispatcher'&&<button className={tab==='audit'?'active':''} onClick={()=>setTab('audit')}><TerminalSquare size={18}/>Audit events</button>}
     </div>
     <div className="sidebar-bottom"><div className="mini-status"><span className="led"/> Training environment</div><p>Used to assess Git, CI/CD, AWS, Linux, deployments and Flutter releases.</p><div className="api-url">API: {BASE}</div></div>
   </aside>
   <main className="content">
     <header className="topbar"><div className="breadcrumbs">NetGeo Training <span>/</span> {config?.project||'FieldOps'} <span>/</span> {tab}</div><div className="topright"><span className="environment">{config?.environment||'local'}</span>{user&&<><span className="username"><UserRound size={16}/>{user.full_name}</span><button className="icon-btn" title="Sign out" onClick={()=>{setToken(null);setUser(null);setOrders([]);setSelected(null)}}><LogOut size={18}/></button></>}</div></header>
     {(!token || !user)?<div className="login-outer"><div className="login-illustration"><div className="line-badge"><Cloud size={18}/>OPERATIONS READINESS</div><h1>Train on a real<br/>incident workflow.</h1><p>One application. Two training projects. Seven competencies to prove.</p><div className="login-features"><div><ShieldCheck/>Role-based access</div><div><Wifi/>Mobile sync workflow</div><div><Gauge/>Health and recovery drills</div></div></div><div className="login-card"><div className="eyebrow">TRAINING SIGN IN</div><h2>Welcome to FieldOps</h2><p>Use the synthetic accounts supplied by your trainer.</p><form onSubmit={login}><label>Username<input value={username} onChange={e=>setUsername(e.target.value)} required autoComplete="username"/></label><label>Password<input type="password" value={password} onChange={e=>setPassword(e.target.value)} required autoComplete="current-password"/></label><button className="primary full" disabled={busy}>Sign in <ArrowRight size={17}/></button></form>{error&&<p className="error">{error}</p>}<div className="hint">Never enter production credentials in this training lab.</div></div></div>:
     <div className="dashboard">
       <div className="pagehead"><div><div className="eyebrow">OPERATIONS / {config?.project || 'PROJECT'} / {config?.environment?.toUpperCase()}</div><h1>{tab==='orders'?'Work order overview':tab==='incidents'?'Incident register':'Audit trail'}</h1><p>Training data only. Validate and document your operational decisions.</p></div><div className="actions"><button className="secondary" onClick={()=>void reload()}><RefreshCw size={16}/>Refresh</button>{tab==='orders'&&user.role==='dispatcher'&&<button className="primary" onClick={()=>setCreateOpen(true)}><FilePlus2 size={16}/>New work order</button>}</div></div>
       {notice&&<div className="notice"><CheckCircle2 size={17}/>{notice}<button onClick={()=>setNotice('')}>×</button></div>}{error&&<div className="errorbar"><AlertTriangle size={17}/>{error}<button onClick={()=>setError('')}>×</button></div>}
       <div className="stats"><div className="stat"><div className="stat-top"><span>All work orders</span><ClipboardList/></div><strong>{user.role==='dispatcher'?(metrics?.total??orders.length):orders.length}</strong><small>Tracked by application</small></div><div className="stat"><div className="stat-top"><span>Open</span><Activity/></div><strong>{metrics?.by_status?.Open??orders.filter(x=>x.status==='Open').length}</strong><small>Awaiting action</small></div><div className="stat"><div className="stat-top"><span>In progress</span><RefreshCw/></div><strong>{metrics?.by_status?.['In Progress']??orders.filter(x=>x.status==='In Progress').length}</strong><small>Work underway</small></div><div className="stat"><div className="stat-top"><span>Reported incidents</span><AlertTriangle/></div><strong>{metrics?.incident_count??incidents.length}</strong><small>Requires tracking</small></div></div>
       {tab==='orders'&&<div className="panel"><div className="panelhead"><div><h3>Service work orders</h3><p>Review, assign and progress tasks.</p></div><div className="filters"><input placeholder="Search site or title" value={q} onChange={e=>setQ(e.target.value)}/><select value={status} onChange={e=>setStatus(e.target.value)}>{['All','Open','In Progress','Resolved'].map(v=><option key={v}>{v}</option>)}</select></div></div><div className="tablewrap"><table><thead><tr><th>Order</th><th>Title / site</th><th>Priority</th><th>Status</th><th>Assigned to</th><th>Action</th></tr></thead><tbody>{filtered.map(o=><tr key={o.id}><td className="mono">#{String(o.id).padStart(4,'0')}</td><td><button className="linkbutton" onClick={()=>setSelected(o.id)}>{o.title}</button><small className="subline">{o.site}</small></td><td><span className={`priority priority-${o.priority.toLowerCase()}`}>{o.priority}</span></td><td><span className={`status status-${o.status.toLowerCase().replace(' ','-')}`}><span className="dot"/>{o.status}</span></td><td>{user.role==='dispatcher'?<select className="inline-select" value={o.assigned_to||''} onChange={e=>void reassign(o,e.target.value)} disabled={busy}><option value="">Unassigned</option>{users.map(u=><option key={u.id} value={u.id}>{u.full_name}</option>)}</select>:user.full_name}</td><td><button className="tiny" disabled={busy||!nextStatus(o.status)} onClick={()=>void move(o)}>{nextStatus(o.status)||'Done'}<ArrowRight size={13}/></button></td></tr>)}</tbody></table>{!filtered.length&&<div className="empty">No work orders match your filters.</div>}</div></div>}
       {tab==='incidents'&&<div className="panel"><div className="panelhead"><div><h3>Reported incidents</h3><p>All reports for work orders you can access.</p></div></div><div className="incidents">{incidents.map(x=><div className="incident" key={x.id}><div className="incidenticon"><AlertTriangle size={19}/></div><div><div><strong>Incident #{x.id}</strong><span className={`priority priority-${x.severity.toLowerCase()}`}>{x.severity}</span></div><p>{x.message}</p><small>Work order #{x.work_order_id} · {fmt(x.created_at)}</small></div></div>)}{!incidents.length&&<div className="empty">No incidents recorded yet.</div>}</div></div>}
       {tab==='audit'&&<div className="panel"><div className="panelhead"><div><h3>Audit events</h3><p>Recent changes and who performed them.</p></div></div><div className="tablewrap"><table><thead><tr><th>Event</th><th>Action</th><th>Object</th><th>Actor</th><th>Timestamp</th></tr></thead><tbody>{audit.map(a=><tr key={a.id}><td className="mono">#{a.id}</td><td>{a.action}</td><td>{a.entity} #{a.entity_id}</td><td>{a.actor}</td><td>{fmt(a.created_at)}</td></tr>)}</tbody></table></div></div>}
       <footer className="footer">FieldOps training workload · Release {config?.release} · {config?.project} · Synthetic data only</footer>
     </div>}
   </main>
   {createOpen&&<div className="modal-backdrop" onClick={()=>setCreateOpen(false)}><div className="modal" onClick={e=>e.stopPropagation()}><div className="modal-title"><h2>Create work order</h2><button onClick={()=>setCreateOpen(false)}>×</button></div><form onSubmit={e=>void addOrder(e)}><label>Title<input required minLength={4} value={newOrder.title} onChange={e=>setNewOrder(o=>({...o,title:e.target.value}))}/></label><label>Site<input required value={newOrder.site} onChange={e=>setNewOrder(o=>({...o,site:e.target.value}))}/></label><label>Description<textarea value={newOrder.description} onChange={e=>setNewOrder(o=>({...o,description:e.target.value}))}/></label><label>Priority<select value={newOrder.priority} onChange={e=>setNewOrder(o=>({...o,priority:e.target.value}))}>{['Low','Medium','High'].map(v=><option key={v}>{v}</option>)}</select></label><label>Assign technician<select value={newOrder.assigned_to} onChange={e=>setNewOrder(o=>({...o,assigned_to:e.target.value}))}><option value="">Unassigned</option>{users.map(u=><option key={u.id} value={u.id}>{u.full_name}</option>)}</select></label><button disabled={busy} className="primary full">Create work order</button></form></div></div>}
   {chosen&&<div className="modal-backdrop" onClick={()=>setSelected(null)}><div className="modal" onClick={e=>e.stopPropagation()}><div className="modal-title"><h2>Work order #{chosen.id}</h2><button onClick={()=>setSelected(null)}>×</button></div><h3>{chosen.title}</h3><p>{chosen.description||'No description provided.'}</p><div className="metadata"><div><small>Location</small><strong>{chosen.site}</strong></div><div><small>Status</small><strong>{chosen.status}</strong></div><div><small>Last updated</small><strong>{fmt(chosen.updated_at)}</strong></div></div><form onSubmit={e=>void addIncident(e)}><h3>Report an incident</h3><label>Severity<select value={severity} onChange={e=>setSeverity(e.target.value)}>{['Low','Medium','High'].map(v=><option key={v}>{v}</option>)}</select></label><label>Incident detail<textarea required minLength={8} value={incidentMessage} onChange={e=>setIncidentMessage(e.target.value)} placeholder="Describe an operational issue"/></label><button className="primary full" disabled={busy}>Submit incident report</button></form></div></div>}
 </div>
}
