'use client';
import {useEffect,useState} from 'react';
import Link from 'next/link';
import {useRouter,useSearchParams} from 'next/navigation';
import Shell from '../../../components/Shell';
import {api,Observation} from '../../../lib/api';
export default function Detail({params}:{params:{id:string}}){return <Shell><Record id={params.id}/></Shell>}
function Record({id}:{id:string}){
 const router=useRouter();const search=useSearchParams();const [row,setRow]=useState<Observation|null>(null);const [error,setError]=useState('');const [loading,setLoading]=useState(true);const [busy,setBusy]=useState(false);const [retry,setRetry]=useState(0);
 useEffect(()=>{setLoading(true);setError('');api<Observation>(`/observations/${id}/`).then(setRow).catch(e=>setError(e.message)).finally(()=>setLoading(false))},[id,retry]);
 async function remove(){if(!confirm('Delete this observation permanently?'))return;setBusy(true);try{await api(`/observations/${id}/`,{method:'DELETE'});router.push('/observations')}catch(e){setError((e as Error).message);setBusy(false)}}
 return <><Link href="/observations" className="back">← Back to observation log</Link><div className="heading"><div className="eyebrow">OBSERVATION #{id}</div><h1>Reading details</h1><p>A single, validated weather observation.</p></div>{search.get('created')==='1' && <div className="success" role="status">Observation saved successfully. Django returned 201 Created.</div>}{error && <div className="error" role="alert">{error} <button onClick={()=>setRetry(v=>v+1)}>Retry</button></div>}{loading ? <p className="loading">Loading observation…</p> : row && <section className="panel detail-panel"><h2>{row.station_name}</h2><p className="muted">{row.district}</p><div className="detail-values"><div><span>Temperature</span><strong>{row.temp_c} °C</strong></div><div><span>Rainfall</span><strong>{row.rain_mm} mm</strong></div></div><dl><dt>Observed at (local)</dt><dd>{new Date(row.observed_at).toLocaleString()}</dd><dt>Observed at (UTC)</dt><dd>{new Date(row.observed_at).toISOString()}</dd><dt>Station ID</dt><dd>{row.station_id}</dd></dl><button className="danger" disabled={busy} onClick={remove}>{busy?'Deleting…':'Delete observation'}</button></section>}</>;
}
