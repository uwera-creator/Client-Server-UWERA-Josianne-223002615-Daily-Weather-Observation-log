'use client';
import { Observation } from '../lib/api';
export default function TemperatureChart({rows}: {rows: Observation[]}) {
 const sorted = [...rows].sort((a,b)=>Date.parse(a.observed_at)-Date.parse(b.observed_at));
 if (!sorted.length) return <div className="empty">No readings yet. Record an observation to see the temperature trend.</div>;
 const values = sorted.map(r=>Number(r.temp_c)); const lo=Math.floor(Math.min(...values))-2; const hi=Math.ceil(Math.max(...values))+2;
 const x=(i:number)=>60+(i/Math.max(1,sorted.length-1))*750; const y=(v:number)=>210-((v-lo)/(hi-lo))*165;
 const points=values.map((v,i)=>`${x(i)},${y(v)}`).join(' ');
 return <div className="chart"><svg viewBox="0 0 860 265" role="img" aria-label="Temperature line chart, in degrees Celsius; chronological readings from the selected station.">
 {[0,1,2,3].map(i=>{const v=lo+(hi-lo)*i/3;return <g key={i}><line x1="60" x2="810" y1={y(v)} y2={y(v)} stroke="#e8edf0"/><text x="46" y={y(v)+4} textAnchor="end" fill="#788692" fontSize="12">{v.toFixed(1)}°</text></g>})}
 <polygon points={`60,210 ${points} ${x(values.length-1)},210`} fill="#e6f4f0"/>
 <polyline points={points} fill="none" stroke="#17826d" strokeWidth="3" strokeLinejoin="round"/>
 {sorted.map((r,i)=><circle key={r.id} cx={x(i)} cy={y(Number(r.temp_c))} r="4" fill="#17826d"><title>{new Date(r.observed_at).toLocaleString()}: {r.temp_c}°C</title></circle>)}
 <text x="60" y="245" fill="#788692" fontSize="12">{new Date(sorted[0].observed_at).toLocaleString()}</text>
 {sorted.length>1 && <text x="810" y="245" textAnchor="end" fill="#788692" fontSize="12">{new Date(sorted[sorted.length-1].observed_at).toLocaleString()}</text>}
 </svg></div>;
}
