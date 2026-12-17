'use client';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { api, supabase } from '../lib/api';
export default function Shell({children}: {children: React.ReactNode}) {
 const pathname = usePathname(); const router = useRouter();
 const [role, setRole] = useState(''); const [error, setError] = useState('');
 useEffect(() => { let active = true; api<{role:string}>('/me/').then(data => {if(active)setRole(data.role)}).catch(e => {
   if(!active)return; if(e.message.startsWith('401')) router.replace('/login'); else setError(e.message);
 }); return () => {active=false}; }, [router]);
 const links = role === 'observer' ? [['/', 'Overview'], ['/observations', 'Observation log'], ['/observations/new', 'Record reading'], ['/stations', 'Stations']] : [];
 return <div className="app-shell"><aside className="sidebar"><Link className="brand" href="/"><span className="brand-icon">☀</span>Daily Weather<span className="brand-sub">OBSERVATION WORKSPACE</span></Link>
 <div className="nav-label">WORKSPACE</div><nav>{links.map(([href,label]) => <Link key={href} className={(pathname === href ? 'active' : '')} href={href}>{label}</Link>)}</nav>
 <div className="sidebar-foot"><span className="avatar">O</span><div>{role || 'Checking access'}<small>Project 105</small></div>{supabase && <button className="signout" onClick={async()=>{await supabase?.auth.signOut();router.push('/login')}}>Sign out</button>}</div></aside>
 <main><header className="topbar"><span>Social impact <span className="slash">/</span> Weather monitoring</span><span className="status"><i/> {supabase ? 'Supabase configured' : 'Local demo'}</span></header>
 {!supabase && <div className="demo-banner">Demo workspace · Fictional sample readings · Supabase login available after configuration</div>}
 <div className="content">{error ? <div role="alert" className="error">{error}<p>Ask the administrator to assign the observer role, then sign in again.</p>{supabase && <button onClick={async()=>{await supabase?.auth.signOut();router.push('/login')}}>Return to login</button>}</div> : role ? children : <p className="loading">Checking access…</p>}</div><footer className="site-footer">© 2026 UWERA Josiane · Student ID 223002615 · All rights reserved.</footer></main></div>;
}
