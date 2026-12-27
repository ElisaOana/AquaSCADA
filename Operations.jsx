import React,{useEffect,useState} from 'react'
export function Operations({x,en,role,online}){
 const t=(ro,english)=>en?english:ro
 const [visible,toggle]=useState(false),[rows,setRows]=useState([]),[status,note]=useState('')
 const admin=role==='Admin'
 useEffect(()=>{
   if(!admin||!visible)return
   let active=true
   async function load(){
     try{let r=await fetch('/audit');if(!r.ok)throw Error()
       const data=await r.json();if(active)setRows(data)
     }catch{if(active)setRows(null)}
   }
   load();let id=setInterval(load,2000)
   return ()=>{active=false;clearInterval(id)}
 },[admin,visible])
 async function send(action,body){
   try{
     let r=await fetch(body?'/settings':'/control/'+action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
     note(r.ok?(body?'saved':''):r.status===422?'invalid':'failed')
   }catch{note('failed')}
 }
 const c=x.config
 return <>
 <div className="row safety">
 <button className="stop" disabled={!role||!online||x.hold==='stop'} onClick={()=>send('stop')}>{t('Oprire de urgență','Emergency stop')}</button>
 {x.inhibit?<><b className="alarm">{x.hold==='stop'?'E-STOP':x.hold?t('Mentenanță','Maintenance'):t('Deblocat · apasă Reia','Released · press Resume')}</b>
 {x.hold&&(admin?<button disabled={!online} onClick={()=>send('release')}>{t('Deblochează','Release')}</button>:<small>{t('Deblocare de către Admin','Admin release required')}</small>)}</>:admin&&<button disabled={!online} onClick={()=>send('maintenance')}>{t('Mentenanță','Maintenance')}</button>}
 <div className="spacer"/><small>{t('Limite nivel','Level limits')} {c.low}% / {c.high}%</small>
 {c.enabled&&<small>{t('Zilnic','Daily')} {c.start} – {c.stop}</small>}
 {admin&&<button onClick={()=>{toggle(!visible);note("")}}>{visible?t('Închide','Close'):t('Configurare și audit','Settings and audit')}</button>}
 </div>
 {status&&<p role="status" className={status==="saved"?"ok":"alarm"}>{status==='saved'?t('Configurare salvată','Settings saved'):status==='invalid'?t('Verifică limitele și orele.','Check limits and times.'):t('Comanda a eșuat. Verifică sesiunea.','Request failed. Check your session.')}</p>}
 {admin&&visible&&<section className="config">
 <form key={JSON.stringify(c)} onSubmit={e=>{e.preventDefault();let d=Object.fromEntries(new FormData(e.target));send('settings',{...d,enabled:!!d.enabled})}}>
 <h2>{t('Alarme și program zilnic · ora laptopului','Alarms and daily schedule · local computer time')}</h2>
 <div className="row fields">
 {['low','high','start','stop'].map((k,i)=><label key={k}>{[t('Minim (%)','Low (%)'),t('Maxim (%)','High (%)'),t('Pornire','Start'),t('Pauză','Pause')][i]}
 <input type={i<2?'number':'time'} name={k} min={[6,81][i]} max={[34,94][i]} defaultValue={c[k]} required/></label>)}
 <label><input type="checkbox" name="enabled" defaultChecked={c.enabled}/>{t('Program activ','Enable schedule')}</label>
 <button className="active" disabled={!online}>{t('Salvează','Save')}</button></div></form>
 <h2>{t('Audit · ultimele 100 de comenzi','Audit · last 100 commands')}</h2>
 <div className="table"><table><thead><tr>{[t('Ora','Time'),t('Cont','Account'),t('Comandă','Command'),t('Detalii','Details')].map(v=><th key={v}>{v}</th>)}</tr></thead>
 <tbody>{rows?.map((row,i)=><tr key={i}>{row.map((v,j)=><td key={j}>{v}</td>)}</tr>)}</tbody></table>
 {!rows&&t('Audit indisponibil','Audit unavailable')}</div>
 </section>}</>
}

