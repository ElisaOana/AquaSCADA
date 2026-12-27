let en=false
const dict={
  "Decantare": "Settling",
  "Filtrare": "Filtration",
  "Stocare": "Storage",
  "Admisie": "Inlet",
  "Filtru colmatat": "Clogged filter",
  "Defecțiune pompă": "Pump failure",
  "Nivel scăzut": "Low level",
  "Nivel ridicat": "High level",
  "Filtru": "Filter",
  "Consum": "Demand",
  "Alarmă": "Alarm",
  "Restabilit": "Restored",
  "Confirmat": "Acknowledged",
  "Sistem": "System",
  "Simulare pornită": "Simulation started",
  "Resetare": "Reset",
  "Mod": "Mode",
  "Reglaj": "Tuning",
  "Reglaj aplicat": "Settings applied",
  "Verifică modul și valorile.": "Check mode and values.",
  "Server indisponibil": "Server unavailable",
  "Apasă Aplică": "Press Apply",
  "Comandă indisponibilă. Reia simularea și încearcă din nou.": "Command unavailable. Resume and retry.",
  "Conexiune întreruptă": "Connection lost",
  "Confirmă alarmele": "Acknowledge alarms",
  "mesaje primite": "messages received",
  "┄ Țintă": "┄ Target",
  "Ora": "Time",
  "Țintă %": "Target %",
  "Debit L/min": "Flow L/min",
  "Alarme": "Alarms",
  "Debit livrat": "Delivery flow",
  "ΔP filtru": "Filter ΔP",
  "Temperatură": "Temperature",
  "Suspensii la ieșire": "Outlet suspended solids",
  "Apă brută": "Raw water",
  "Distribuție": "Delivery",
  "Reglaj PID": "PID tuning",
  "Aplică": "Apply",
  "Valori inițiale": "Defaults",
  "Istoric proces": "Process history",
  "Ultimele 120 măsurători · actualizare la 5 s": "Last 120 samples · updated every 5 s",
  "Conectare la simulator…": "Connecting to simulator…",
  "Stație de tratare a apei": "Water treatment plant",
  "Niveluri · %": "Levels · %",
  "Ultimul minut": "Last minute",
  "Comenzi": "Controls",
  "Țintă T-03": "T-03 target",
  "P-02 · Debit relativ": "P-02 · Relative flow",
  "Simulare defecțiuni · apasă din nou pentru remediere": "Simulate faults · press again to clear",
  "Jurnal de evenimente": "Event log",
  "Schema procesului": "Process diagram",
  "Model educațional local · Date simulate · Fără echipamente conectate": "Local educational model · Simulated data · No equipment connected",
  "Eroare de conexiune": "Connection error",
  "Se încarcă…": "Loading…",
  "PAUZĂ": "PAUSED",
  "SIMULARE": "SIMULATION",
  "DECONECTAT": "DISCONNECTED",
  "activ": "online",
  "☾ Întunecat": "☾ Dark",
  "☼ Luminos": "☼ Light",
  "Închide istoricul": "Close history",
  "Istoric": "History",
  "▶ Reia": "▶ Resume",
  "Ⅱ Pauză": "Ⅱ Pause",
  "Date indisponibile": "Data unavailable",
  "Fără alarme": "No alarms",
  "Praguri": "Thresholds",
  "Blocat": "Blocked",
  "Pompă defectă": "Pump failure",
  "Control cu histerezis": "Hysteresis control",
  "Control manual": "Manual control",
  "P-02 pornește sub ": "P-02 starts at ",
  "% și se oprește la ": "% and stops at ",
  "Comandă fiecare dispozitiv separat. Limitele de 5% și 95% rămân active.": "Control each device separately. The 5% and 95% limits remain active."
}
function tr(v){if(!en)return v;if(dict[v])return dict[v];return v.split(' | ').map(s=>s.split(' · ').map(t=>dict[t]||t).join(' · ')).join(' | ')}
import React,{useEffect,useState} from 'react'
import {createRoot} from 'react-dom/client'
const colors=['#f7b867','#50c0ff','#39dfc4'], names=['Decantare','Filtrare','Stocare'], devices=['V-01 · Admisie','P-01 · Filtru','P-02 · Transfer','V-02 · Consum']
function Diagram({x}){
 const pipe=(d,i)=><g><path d={d} stroke="var(--line)" strokeWidth="13" fill="none"/><path d={d} stroke="var(--base)" strokeWidth="7" fill="none"/>{x.flows[i]>0&&!x.paused&&<path className="flow" d={d} stroke="#43daca" strokeWidth="3" fill="none"/>}</g>
 return <svg viewBox="0 0 1120 310" className="scheme">
 <defs>
 <pattern id="grid" width="19" height="19" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".9" fill="var(--line)"/></pattern>
 {colors.map((c,i)=><linearGradient key={i} id={'w'+i} x2="0" y2="1"><stop stopColor={c} stopOpacity=".55"/><stop offset="1" stopColor={c} stopOpacity=".11"/></linearGradient>)}
 </defs>
 <rect width="1120" height="310" fill="url(#grid)"/>
 {pipe('M18 100H122',0)}{pipe('M290 202H370V100H476',1)}{pipe('M644 202H749V100H830',2)}{pipe('M998 202H1100',3)}
 {x.levels.map((v,i)=><g key={i} transform={'translate('+(122+354*i)+' 0)'} textAnchor="middle">
 <text x="84" y="34" className="label">T-0{i+1} · {tr(names[i])}</text>
 <path d="M22 248v10m124-10v10" stroke="var(--dim)" strokeWidth="12"/>
 <rect y="58" width="168" height="190" rx="17" stroke="var(--dim)" strokeWidth="2" fill="var(--panel)"/>
 <clipPath id={'tank'+i}><rect x="5" y="63" width="158" height="180" rx="13"/></clipPath>
 <g clipPath={'url(#tank'+i+')'}><rect x="5" width="158" y={243-1.8*v} height={v*1.8} fill={'url(#w'+i+')'}/><path d={'M5 '+(243-1.8*v)+'h158'} stroke={colors[i]} strokeWidth="2"/></g>
 {Array.from({length:11},(_,j)=><path key={j} d={'M10 '+(73+16*j)+'h'+(j%5?6:13)} stroke="var(--dim)"/>)}
 <text x="88" y="153" fontSize="31" fontWeight="650">{v.toFixed(1)}%</text>
 <text x="88" y="176" fontSize="14">{(v*[1.2,1,1.5][i]).toFixed(1)} L</text>
 <text x="84" y="284" className="small">{x.solids[i].toFixed(2)} mg/L</text></g>)}
 {[[64,100],[370,202],[749,202],[1050,202]].map(([u,v],i)=>{
 const col=i===1&&x.faults.includes('pump')?'#ff7379':x.flows[i]?'#34dac0':'var(--dim)'
 return <g key={i} transform={'translate('+u+' '+v+')'} textAnchor="middle">
 <circle r="23" stroke={col} fill="var(--panel)" strokeWidth="2"/>
 {i===1||i===2?<g className={x.flows[i]&&!x.paused?'spin':''}>{[0,120,240].map(r=><path key={r} transform={'rotate('+r+')'} fill={col} d="M0 0 Q-12 -9 0 -16 Q10 -9 0 0"/>)}</g>:<path d="M-12 -10L12 10V-10L-12 10Z" fill={col}/>}
 <text y="44" className="small">{devices[i].split(' ')[0]}</text>
 <text y="63" fontSize="13" style={{fill:col}}>{x.flows[i].toFixed(1)} L/min</text></g>})}
 <g transform="translate(422 100)"><rect x="-18" y="-30" rx="6" width="36" height="60" stroke={x.faults.includes('filter')?'#ff7379':'var(--dim)'} strokeWidth="2" fill="var(--panel)"/>{[-18,-9,0,9,18].map(y=><path key={y} d={'M-11 '+y+'h22'} stroke="var(--dim)" strokeWidth="3"/>)}<text textAnchor="middle" y="-40" className="small">F-01</text></g>
 {x.auto&&<g><line x1="827" x2="1002" y1={243-x.target*1.8} y2={243-x.target*1.8} stroke="var(--text)" strokeDasharray="4 5"/><text x="1010" y={247-x.target*1.8} className="small">{x.target}%</text></g>}
 <text x="64" y="54" textAnchor="middle" className="small">{tr('Apă brută')}</text><text x="1050" y="156" textAnchor="middle" className="small">{tr('Distribuție')}</text>
 </svg>
}
function Trend({data}){
 const span=Math.max(0,data.length-1)
 return <><svg className="trend" viewBox="0 0 600 148" preserveAspectRatio="none">
 {[0,25,50,75,100].map(v=><g key={v}><path d={'M36 '+(132-v*1.2)+'H596'} stroke="var(--line)" strokeDasharray="4 4"/><text x="0" y={136-v*1.2} fontSize="12">{v}</text></g>)}
 {data.at(-1).auto&&<polyline fill="none" stroke="var(--dim)" strokeDasharray="5 5" points={data.map((d,j)=>[36+560*j/Math.max(20,span),132-1.2*d.target].join(',')).join(' ')}/>}
 {colors.map((c,i)=><polyline key={i} fill="none" stroke={c} strokeWidth="2.4" points={data.map((d,j)=>[36+560*j/Math.max(20,span),132-1.2*d.levels[i]].join(',')).join(' ')}/>)}</svg>
 <div className="legend">{names.map((n,i)=><span key={n}><b style={{color:colors[i]}}>━ </b>{tr(n)}</span>)}{data.at(-1).auto&&<span>{tr('┄ Țintă')}</span>}<small>{Math.round(data.at(-1).t-data[0].t)} s</small></div></>
}
function Tuning({x,lock}){
 const [values,change]=useState(x.gains),[msg,note]=useState('')
 const update=async e=>{
  e.preventDefault()
  try{
   const r=await fetch('/pid',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kp:+values[0],ki:+values[1],kd:+values[2]})})
   note(r.ok?'Reglaj aplicat':'Verifică modul și valorile.')
  }catch{note('Server indisponibil')}
 }
 return <form onSubmit={update}><div className="row"><h2>{tr('Reglaj PID')}</h2><div className="spacer"/><small>P-02 · {x.output}%</small></div>
 <div className="tune">{['Kp','Ki','Kd'].map((l,i)=><label key={l}>{l}<input required type="number" step="any" min="0" max={[30,3,10][i]} value={values[i]} onChange={e=>{change(values.map((v,j)=>j===i?e.target.value:v));note('')}}/></label>)}</div>
 <div className="row"><button disabled={lock} className="active">{tr('Aplică')}</button><button type="button" onClick={()=>{change([8,.32,.8]);note('Apasă Aplică')}}>{tr('Valori inițiale')}</button><small>{tr(msg)}</small></div>
 </form>
}
function History(){
 const [rows,load]=useState(null)
 useEffect(()=>{let on=true;async function refresh(){try{const r=await fetch('/history');const obj=await r.json();if(on)load(obj.rows)}catch{if(on)load(false)}}refresh();const id=setInterval(refresh,5000);return ()=>{on=false;clearInterval(id)}},[])
 return <section className="history"><div className="row"><h2>{tr('Istoric proces')}</h2><div className="spacer"/><small>{tr('Ultimele 120 măsurători · actualizare la 5 s')}</small></div>
 <div className="table"><table><thead><tr>{['Ora','Mod','T-01 %','T-02 %','T-03 %','Țintă %','P-02 %','Debit L/min','ΔP bar','Temp. °C','Alarme'].map(n=><th key={n}>{tr(n)}</th>)}</tr></thead>
 <tbody>{rows&&rows.map((r,j)=><tr key={j}><td>{r[0].slice(0,19).replace('T',' ')}</td>{[12,2,3,4,14,15,8,9,10,13].map(i=><td key={i}>{i===13?tr(r[i]||''):r[i]??'–'}</td>)}</tr>)}</tbody></table>{!rows&&<p>{rows===false?tr('Eroare de conexiune'):tr('Se încarcă…')}</p>}</div></section>
}
import {Operations} from './Operations'
function App(){
 const [lang,changeLang]=useState(localStorage.lang||'ro'),[role,setRole]=useState(''),[bad,fail]=useState(false)
 en=lang==='en'
 document.documentElement.lang=lang
 document.title='AquaSCADA | '+tr('Stație de tratare a apei')
 useEffect(()=>{const refresh=()=>fetch('/session').then(r=>r.json()).then(setRole).catch(()=>setRole(''));refresh();const id=setInterval(refresh,15000);return ()=>clearInterval(id)},[])
 const [pending,ask]=useState(''),[busy,wait]=useState(false),[notice,show]=useState('')
 function promptRole(key){fail(false);show('');ask(key==='reset'?'reset':x.paused?'resume':'pause')}
 async function login(body){
 try{let r=await fetch('/session',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
 fail(!r.ok);if(r.ok){
 setRole(await r.json())
 if(pending&&!body.logout){
 const action=pending;ask('')
 if(action==='reset'||(action==='resume')===x.paused)await send(action==='reset'?'reset':'pause',true)
 }
 }}catch{fail(true)}
 }
 useEffect(()=>{if(!notice)return;const id=setTimeout(()=>show(''),3500);return ()=>clearTimeout(id)},[notice]); const admin=role==='Admin'

 const [history,openHistory]=useState(false)
 const [data,set]=useState([]),[online,connect]=useState(false),[light,theme]=useState(false),[error,err]=useState('')
 useEffect(()=>{function start(){
 let ws=new WebSocket('ws://'+location.host+'/live')
 ws.onopen=()=>fetch('/session').then(r=>r.json()).then(setRole).catch(()=>setRole(''));ws.onmessage=e=>{let m=JSON.parse(e.data);connect(true);set(old=>old.length&&m.t===old.at(-1).t?[...old.slice(0,-1),m]:old.length&&m.t<old.at(-1).t?[m]:[...old.slice(-119),m])}
 ws.onclose=()=>{connect(false);show('');setTimeout(start,1500)}
 } start()},[])
 const send=async (key,authorized=false)=>{
 const main=key==='pause'||key==='reset'
 if(main&&!authorized&&(!role||(key==='reset'&&!admin)))return promptRole(key)
 if(main){wait(true);show('')}
 try{
 const r=await fetch('/control/'+(key==='pause'&&x.inhibit?'resume':key),{method:'POST'})
 if(main&&r.status===403){promptRole(key);return}
 if(!r.ok)throw Error()
 err('')
 if(main){
 const state=await r.json()
 set(old=>key==='reset'?[state]:[...old.slice(0,-1),state])
 show(key==='reset'?(en?'Simulation reset':'Simulare resetată'):state.paused?(en?'Paused':'Simulare oprită temporar'):(en?'Resumed':'Simulare reluată'))
 }
 }catch{const message=en?'Command failed. Check the connection.':'Comanda a eșuat. Verifică legătura cu serverul.';main?show(message):err(message)}
 finally{if(main)wait(false)}
 }
 const x=data.at(-1)
 if(!x)return <h2>{tr('Conectare la simulator…')}</h2>
 const lock=!online||x.paused||!role
 return <main className={(light?'light ':'')+((!online||x.paused)?'paused':'')}>
 <header><svg width="35" height="38" viewBox="0 0 36 40"><path fill="#38ddbf" d="M18 1C13 10 2 19 2 25a16 15 0 0032 0C34 19 23 10 18 1"/><path d="M5 25q7-6 13 0t13 0M9 31q4-4 9 0t9 0" fill="none" stroke="#092130" strokeWidth="2.5"/></svg><strong>Aqua<span>SCADA</span></strong><div className="status" style={{color:online?'var(--accent)':'#ff7379'}}>{online?x.paused?tr('PAUZĂ'):tr('SIMULARE'):tr('DECONECTAT')}</div><span className={'mqtt '+(online&&x.mqtt?'ok':'alarm')} title="127.0.0.1:18883 · aqua/telemetry">MQTT {online&&x.mqtt?tr('activ'):'offline'}</span><div className="spacer"/><button className="lang" aria-label="RO / EN" onClick={()=>{show('');err('');localStorage.lang=en?'ro':'en';changeLang(localStorage.lang)}}><b className={!en?'ok':''}>RO</b> / <b className={en?'ok':''}>EN</b></button><button onClick={()=>theme(!light)}>{light?tr('☾ Întunecat'):tr('☼ Luminos')}</button><a href="/history.csv">↓ CSV</a><a href="/history.xlsx">↓ Excel</a><a href="/reports.csv">{en?'Reports':'Rapoarte'}</a></header>
 <article><div className="row auth"><small>Modbus TCP · 15020</small><div className="spacer"/>
 {pending?<form key={pending} className="row" onSubmit={e=>{e.preventDefault();login(Object.fromEntries(new FormData(e.target)))}}>
 <b>{pending==='reset'?(en?'Reset requires Admin':'Reset necesită rolul Admin'):(en?'Sign in to control the simulation':'Autentifică-te pentru a controla simularea')}</b>
 <small>{en?'Password in access.local':'Parola este în access.local'}</small>
 <select name="name">{pending!=='reset'&&<option>Operator</option>}<option>Admin</option></select>
 <input autoFocus required name="password" type="password" autoComplete="current-password" placeholder={en?'Password':'Parolă'}/>
 <button className="active" disabled={busy}>{pending==='reset'?(en?'Sign in and reset':'Intră și resetează'):pending==='resume'?(en?'Sign in and resume':'Intră și reia'):(en?'Sign in and pause':'Intră și pune pauză')}</button>
 <button type="button" onClick={()=>{ask('');fail(false)}}>{en?'Cancel':'Anulează'}</button>
 </form>:role?<><b>{role}</b><button onClick={()=>login({logout:true})}>{en?'Sign out':'Ieșire'}</button></>:<form className="row" onSubmit={e=>{e.preventDefault();login(Object.fromEntries(new FormData(e.target)))}}>
 <small>{en?'View only. Keys in access.local':'Doar vizualizare. Chei în access.local'}</small><select name="name"><option>Operator</option><option>Admin</option></select>
 <input name="password" autoComplete="current-password" type="password" placeholder={en?'Password':'Parolă'} required/><button>{en?'Sign in':'Autentificare'}</button></form>}
 {bad&&<small className="alarm">{en?'Login failed':'Autentificare eșuată'}</small>}</div></article>
 <article><div className="row"><h1>{tr('Stație de tratare a apei')}</h1><div className="spacer"/><button className={history?'active':''} onClick={()=>openHistory(!history)}>{history?tr('Închide istoricul'):tr('Istoric')}</button><small role="status">{notice}</small><small>t = {Math.floor(x.t)} s</small><button disabled={busy||!online||!!x.hold} onClick={()=>send('pause')}>{x.paused?tr('▶ Reia'):tr('Ⅱ Pauză')}</button><button disabled={busy||!online||x.inhibit} onClick={()=>send('reset')}>↻ Reset</button></div>
 <Operations x={x} en={en} role={role} online={online}/>
 {!online&&<p className="alarm">{en?'Connection lost. Showing last readings. Reconnecting…':'Conexiune pierdută. Se afișează ultimele valori. Reconectare…'}</p>}
 {history&&<History/>}<div className="metrics">{[['Debit livrat',x.flows[3].toFixed(1),'L/min'],['ΔP filtru',x.pressure.toFixed(2),'bar'],['Temperatură',x.temp.toFixed(1),'°C'],['Suspensii la ieșire',x.solids[2].toFixed(2),'mg/L']].map(([n,v,u])=><section key={n}><small>{tr(n)}</small><div className="num">{v} <small>{u}</small></div></section>)}</div>
 <section className="process"><div className="row"><h2>{tr('Schema procesului')}</h2><span className="tag">{x.mode}</span><div className="spacer"/><span className={x.alarms.length?'alarm':'ok'}>{!online?tr('Date indisponibile'):x.alarms.length?x.alarms.map(tr).join('  /  '):tr('Fără alarme')}</span></div><div className="scroll"><Diagram x={x}/></div></section>
 <section className="energy"><h2>{en?'Performance since reset · estimated energy':'Performanță de la resetare · energie estimată'}</h2><div className="kpis">{[
 [en?'Pump power':'Putere pompe','kW','kW'],[en?'Energy':'Energie','kWh','kWh'],[en?'Delivered':'Volum livrat','m3','m³'],[en?'Specific energy':'Consum specific','specific','kWh/m³'],[en?'Alarm-free time':'Timp fără alarme','normal','%'],[en?'Mean absolute error':'Eroare absolută medie','mae','pp']].map(([n,k,u])=><div key={k}><small>{n}</small><strong>{x.metrics[k]??'–'} <small>{u}</small></strong></div>)}</div></section>
 <div className="bottom"><section><div className="row"><h2>{tr('Niveluri · %')}</h2><div className="spacer"/><small>{tr('Ultimul minut')}</small></div><Trend data={data}/></section>
 <section><div className="row"><h2>{tr('Comenzi')}</h2><div className="spacer"/>{['pid','auto','manual'].map(m=><button key={m} disabled={lock} className={x.mode===m.toUpperCase()?'active':''} onClick={()=>send(m)}>{m==='pid'?'PID':m==='auto'?tr('Praguri'):'Manual'}</button>)}</div>
 {x.auto?<div className="row middle">{tr('Țintă T-03')}<div className="spacer"/><button disabled={lock||x.target<=35} onClick={()=>send('down')}>−</button><b>{x.target}%</b><button disabled={lock||x.target>=80} onClick={()=>send('up')}>+</button></div>:<div className="devices">{devices.map((n,i)=><button key={n} disabled={lock} onClick={()=>send(i)} className={x.request[i]?'active':''}>{tr(n)} · {x.request[i]?x.flows[i]?'ON':tr('Blocat'):'OFF'}</button>)}</div>}
 <div className="row meter"><small>{tr('P-02 · Debit relativ')}</small><progress max="100" value={x.output}/><b>{x.output}%</b></div><small>{tr('Simulare defecțiuni · apasă din nou pentru remediere')}</small>
 <div className="row faults">{['filter','pump'].map((m,i)=><button disabled={!admin||lock} key={m} className={x.faults.includes(m)?'fault':''} onClick={()=>send(m)}>{i?tr('Pompă defectă'):tr('Filtru colmatat')}</button>)}</div>{error&&<p>{tr(error)}</p>}</section></div>
 <div className="bottom"><section><div className="row"><h2>{tr('Jurnal de evenimente')}</h2><div className="spacer"/><button onClick={()=>send('ack')} disabled={!role||!online||x.alarms.length===x.ack.length}>{tr('Confirmă alarmele')} ({x.alarms.length-x.ack.length})</button></div>
 <div className="events">{x.events.map(([stamp,type,m],i)=><div key={i}><small title={stamp}>{stamp.slice(11,19)}</small><b className={type==='Alarmă'?'alarm':type==='Restabilit'?'ok':''}>{tr(type)}</b><span>{tr(m)}</span></div>)}</div></section>
 <section>{x.mode==='PID'?<Tuning x={x} lock={lock||!admin} key={x.gains.join('-')}/>:<><h2>{x.auto?tr('Control cu histerezis'):tr('Control manual')}</h2><p className="help">{x.auto?tr('P-02 pornește sub ')+(x.target-5)+tr('% și se oprește la ')+(x.target+5)+'%.':tr('Comandă fiecare dispozitiv separat. Limitele de 5% și 95% rămân active.')}</p></>}
 <div className="tele"><small>MQTT · 127.0.0.1:18883</small><small>{x.packets} {tr('mesaje primite')}</small></div></section></div>
 <footer>{tr('Model educațional local · Date simulate · Fără echipamente conectate')}</footer></article></main>
}
createRoot(document.getElementById('root')).render(<App/>)


