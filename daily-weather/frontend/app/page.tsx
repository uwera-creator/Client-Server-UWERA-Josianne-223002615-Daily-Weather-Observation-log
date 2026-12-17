// Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
// Project 105 - Daily Weather Observation Log
'use client';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import Shell from '../components/Shell';
import TemperatureChart from '../components/TemperatureChart';
import { api, Station, Observation, Page, RainMonth } from '../lib/api';
export default function Dashboard() {return <Shell><Overview/></Shell>}
function Overview() {
 const [stations,setStations]=useState<Station[]>([]); const [station,setStation]=useState('');
 const [rows,setRows]=useState<Observation[]>([]); const [months,setMonths]=useState<RainMonth[]>([]);
 const [count,setCount]=useState(0); const [loading,setLoading]=useState(true); const [error,setError]=useState(''); const [reload,setReload]=useState(0);
 useEffect(()=>{api<Page<Station>>('/stations/?page_size=100').then(p=>{setStations(p.results);if(p.results.length)setStation(String(p.results[0].id))}).catch(e=>{setError(e.message);setLoading(false)})},[reload]);
 useEffect(()=>{if(!station){setLoading(false);return;}let active=true;setLoading(true);setError('');Promise.all([
 api<Page<Observation>>(`/observations/?station_id=${station}&page_size=100&ordering=-observed_at`),api<RainMonth[]>(`/analytics/monthly-rainfall/?station_id=${station}`)
 ]).then(([p,m])=>{if(active){setRows(p.results);setCount(p.count);setMonths(m)}}).catch(e=>{if(active)setError(e.message)}).finally(()=>{if(active)setLoading(false)});return()=>{active=false}},[station,reload]);
 const latest=rows[0];const lastMonth=months[months.length-1];
 return <><div className="heading"><div className="eyebrow">FIELD OBSERVATIONS</div><h1>Weather, at a glance.</h1><p>A clear picture of the conditions at your station.</p><Link className="button primary" href="/observations/new">＋ Record reading</Link></div>
 <div className="section-toolbar"><label>Monitoring station <select value={station} onChange={e=>setStation(e.target.value)}><option value="">Select a station</option>{stations.map(s=><option key={s.id} value={s.id}>{s.name} · {s.district}</option>)}</select></label><span className="muted">All timestamps displayed in your local timezone</span></div>
 {error && <div role="alert" className="error">{error} <button onClick={()=>setReload(v=>v+1)}>Retry</button></div>}
 {loading ? <p className="loading">Loading station readings…</p> : <><div className="metrics"><div className="metric"><span>Latest temperature</span><strong>{latest ? Number(latest.temp_c).toFixed(1) : '—'}<em> °C</em></strong><small>{latest ? new Date(latest.observed_at).toLocaleString() : 'No observations yet'}</small></div><div className="metric"><span>Latest rainfall</span><strong>{latest ? Number(latest.rain_mm).toFixed(1) : '—'}<em> mm</em></strong><small>Rainfall recorded at last observation</small></div><div className="metric"><span>Monthly average rainfall</span><strong>{lastMonth ? lastMonth.average_rain_mm.toFixed(1) : '—'}<em> mm</em></strong><small>{lastMonth ? `${lastMonth.month} · ${lastMonth.observation_count} readings` : 'No monthly data'}</small></div><div className="metric"><span>Total observations</span><strong>{count}</strong><small>For the selected station</small></div></div>
 <section className="panel"><div className="panel-heading"><div><h2>Temperature trend</h2><p>Most recent 100 readings · chronological order</p></div><span className="chart-key">● Temperature (°C)</span></div><TemperatureChart rows={rows}/></section>
 <div className="two-column"><section className="panel"><div className="panel-heading"><h2>Recent observations</h2><Link href="/observations">View all →</Link></div>{!rows.length ? <p className="empty">No readings at this station.</p> : <div className="table-wrap"><table><thead><tr><th>Observed at</th><th>Temperature</th><th>Rainfall</th><th></th></tr></thead><tbody>{rows.slice(0,5).map(r=><tr key={r.id}><td>{new Date(r.observed_at).toLocaleString()}</td><td>{r.temp_c} °C</td><td>{r.rain_mm} mm</td><td><Link href={`/observations/${r.id}`}>Details →</Link></td></tr>)}</tbody></table></div>}</section>
 <section className="panel"><div className="panel-heading"><h2>Monthly rainfall</h2></div><p className="helper">Average per observation, not a total or a daily average.</p>{months.length ? <ul className="month-list">{months.map(m=><li key={m.month}><span>{m.month}<small>{m.observation_count} readings</small></span><strong>{m.average_rain_mm.toFixed(2)} <small>mm</small></strong></li>)}</ul> : <p className="empty">No rainfall data yet.</p>}</section></div></>}
 <div className="note"><b>Built for reliable observations.</b> Django validates −60°C to 60°C and allows only one reading per station per UTC hour.</div></>;
}
