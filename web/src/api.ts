export type User = {id:number; username:string; full_name:string; role:'dispatcher'|'technician'};
export type Order = {id:number; title:string; site:string; description:string; priority:'Low'|'Medium'|'High'; status:'Open'|'In Progress'|'Resolved'; assigned_to:number|null; created_at:string; updated_at:string};
export type Incident = {id:number;work_order_id:number;created_by:number;message:string;severity:string;created_at:string};
export type Metrics = {total:number;by_status:Record<string,number>;incident_count:number};
export type Config = {project:string;environment:string;release:string;s3_evidence_enabled:boolean;ses_alerts_enabled:boolean};
export type Audit = {id:number;action:string;actor:string;entity:string;entity_id:number;created_at:string};

export const BASE = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');

export async function api<T>(path:string, token?:string, method='GET', body?:object):Promise<T> {
  const res=await fetch(`${BASE}${path}`,{method,headers:{...(token?{Authorization:`Bearer ${token}`}:{ }), ...(body?{'Content-Type':'application/json'}:{})},body:body?JSON.stringify(body):undefined});
  if(!res.ok){let msg=`HTTP ${res.status}`;try{const data=await res.json();if(typeof data.detail==='string')msg=data.detail;}catch{};throw new Error(msg);}
  return res.json() as Promise<T>;
}
export function nextStatus(value:Order['status']):Order['status']|null {return value==='Open'?'In Progress':value==='In Progress'?'Resolved':null;}
