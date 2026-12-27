import sys, asyncio, sqlite3, csv, io, time, webbrowser
from pathlib import Path
from contextlib import asynccontextmanager, suppress
from datetime import datetime
root = Path(__file__).resolve().parent
sys.path.insert(0,str(root/'.runtime'))
from fastapi import FastAPI, WebSocket, Response, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
import uvicorn
from plant import Plant

from telemetry import Telemetry
from pydantic import BaseModel, Field
from openpyxl import Workbook
import station as st
from operations import Operations, Settings
plant = Plant()
bus = Telemetry()
events = []
active = set()
ack = set()

def log_event(db,kind,message):
    row=[datetime.now().astimezone().isoformat(timespec='seconds'),kind,message]
    db.execute('INSERT INTO events VALUES (?,?,?)',row)
    db.commit()
    events.insert(0,row)
    del events[50:]

def update_alarms(db):
    for message in sorted(plant.messages-active): log_event(db,'Alarmă',message)
    for message in sorted(active-plant.messages): log_event(db,'Restabilit',message)
    active.clear()
    active.update(plant.messages)
    ack.intersection_update(active)

def outlook():
    return dict(**plant.read(),**ops.state(),metrics=st.meter.read(),**bus.state(),events=events[:12],ack=sorted(ack))

origin = 'http://127.0.0.1:8765'
columns = 'timestamp,seconds,T01_pct,T02_pct,T03_pct,in_Lmin,P01_Lmin,P02_Lmin,out_Lmin,dP_bar,temp_C,T03_mgL,mode,alarms,target_pct,output_pct,Kp,Ki,Kd'

async def loop(db):
    last = time.monotonic()
    sent=last-1
    while True:
        await asyncio.sleep(.25)
        now=time.monotonic()
        dt=min(now-last,.5)
        last=now
        if now-sent>=1:
            bus.send(plant.read())
            sent=now
        ops.tick(datetime.now())
        st.registers(plant)
        if plant.paused: continue
        plant.step(dt)
        update_alarms(db)
        for m in (st.meter,st.window): m.step(plant,dt)
        if st.window.seconds>=60:st.save(db)
        if int(plant.time)!=int(plant.time-dt):
            x=plant.read()
            db.execute('INSERT INTO samples VALUES ('+','.join(['?']*19)+')',
                [datetime.now().astimezone().isoformat(timespec='seconds'),x['t'],*x['levels'],*x['flows'],
                 x['pressure'],x['temp'],x['solids'][2],x['mode'],' | '.join(x['alarms']),plant.target,x['output'],*x['gains']])
            db.commit()

@asynccontextmanager
async def lifespan(app):
    app.state.db=db=sqlite3.connect(root/'history.sqlite')
    db.execute('CREATE TABLE IF NOT EXISTS samples ('+columns+')')
    existing={row[1] for row in db.execute('PRAGMA table_info(samples)')}
    for name in columns.split(','):
        if name not in existing: db.execute('ALTER TABLE samples ADD COLUMN '+name+' REAL')
    db.execute('CREATE TABLE IF NOT EXISTS events (stamp TEXT,kind TEXT,message TEXT)')
    events[:]=list(db.execute('SELECT * FROM events ORDER BY rowid DESC LIMIT 50'))
    log_event(db,'Sistem','Simulare pornită')
    db.execute('CREATE TABLE IF NOT EXISTS reports (end_time,duration,kwh,m3,specific,normal,mae)')
    global ops
    ops=Operations(db,plant,st.meter)
    update_alarms(db)
    modbus=await st.start_modbus()
    await bus.start()
    task=asyncio.create_task(loop(db))
    try: yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError): await task
        st.save(db)
        await modbus.shutdown()
        await bus.stop()
        db.close()

app=FastAPI(lifespan=lifespan)
st.routes(app,root,origin)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=['127.0.0.1','localhost'])

@app.websocket('/live')
async def live(ws:WebSocket):
    if ws.headers.get('origin')!=origin:
        await ws.close()
        return
    await ws.accept()
    async def stream():
        while True:
            await ws.send_json(outlook())
            await asyncio.sleep(.5)
    task=asyncio.create_task(stream())
    try:
        while (await ws.receive())['type']!='websocket.disconnect': pass
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError,RuntimeError,OSError): await task

@app.post('/control/{key}')
async def command(key:str,request:Request):
    if request.headers.get('origin')!=origin: raise HTTPException(403)
    st.require(request,key in ('filter','pump','reset','release','maintenance'))
    actor=st.role(request)
    if key in ('stop','maintenance','release','resume'):
        ops.switch(key,actor)
        update_alarms(app.state.db)
        return outlook()
    if ops.inhibit and key!='ack':raise HTTPException(409)
    db=app.state.db
    if key=='ack':
        for item in sorted(active-ack): log_event(db,'Confirmat',item)
        ops.audit(actor,key,sorted(active-ack))
        ack.update(active)
        return outlook()
    if key=='pause': plant.paused=not plant.paused
    elif key=='reset':
        st.save(db)
        st.meter.__init__()
        plant.__init__()
        ops.limits()
        ops.previous=None
        ops.tick(datetime.now())
        update_alarms(db)
        log_event(db,'Sistem','Resetare')
    elif plant.paused: raise HTTPException(409)
    elif key in ('auto','manual','pid'):
        plant.auto=key!='manual'
        plant.pid=key=='pid'
        log_event(db,'Mod',key.upper())
    elif key in ('pump','filter'): plant.faults.symmetric_difference_update({key})
    elif key in ('up','down'): plant.target=max(35,min(80,plant.target+(5 if key=='up' else -5)))
    elif key in ('0','1','2','3') and not plant.auto:
        i=int(key)
        plant.request[i]=not plant.request[i]
    else: raise HTTPException(400)
    if key in ('pump','filter'):
        plant.evaluate()
        update_alarms(db)
    ops.audit(actor,key,dict(paused=plant.paused,target=plant.target,requests=plant.request,faults=sorted(plant.faults)))
    return outlook()

class Gains(BaseModel):
    kp:float=Field(ge=0,le=30)
    ki:float=Field(ge=0,le=3)
    kd:float=Field(ge=0,le=10)

@app.post('/pid')
async def tune(g:Gains,request:Request):
    if request.headers.get('origin')!=origin: raise HTTPException(403)
    st.require(request,True)
    if plant.paused or not (plant.pid and plant.auto): raise HTTPException(409)
    plant.kp,plant.ki,plant.kd=g.kp,g.ki,g.kd
    ops.audit(st.role(request),"pid",g.model_dump_json())
    plant.tracking=True
    log_event(app.state.db,'Reglaj',f'Kp={g.kp}, Ki={g.ki}, Kd={g.kd}')
    return outlook()

@app.get('/audit')
async def audit(request:Request):
    st.require(request,True)
    return list(app.state.db.execute('SELECT * FROM audit ORDER BY rowid DESC LIMIT 100'))

@app.post('/settings')
async def settings(request:Request,c:Settings):
    if request.headers.get('origin')!=origin:raise HTTPException(403)
    st.require(request,True)
    ops.configure(c,st.role(request))
    update_alarms(app.state.db)
    return outlook()

@app.get('/history')
async def records():
    return dict(columns=columns.split(','),rows=list(app.state.db.execute('SELECT * FROM samples ORDER BY rowid DESC LIMIT 120')))

@app.get('/history.xlsx')
def excel():
    book=Workbook(write_only=True)
    with sqlite3.connect(root/'history.sqlite') as conn:
        for title,query,headers in [('Proces','SELECT * FROM samples ORDER BY rowid DESC LIMIT 86400',columns.split(',')),('Evenimente','SELECT * FROM events ORDER BY rowid DESC LIMIT 10000',['Ora','Tip','Mesaj'])]:
            sheet=book.create_sheet(title)
            sheet.append(headers)
            for row in conn.execute(query): sheet.append(row)
    buf=io.BytesIO()
    book.save(buf)
    return Response(buf.getvalue(),media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',headers={'Content-Disposition':'attachment; filename="aqua-history.xlsx"'})


@app.get('/history.csv')
async def history():
    data=io.StringIO()
    writer=csv.writer(data)
    writer.writerow(columns.split(','))
    writer.writerows(app.state.db.execute('SELECT * FROM samples ORDER BY rowid DESC LIMIT 86400'))
    return Response(data.getvalue().encode('utf-8-sig'),media_type='text/csv',
        headers={'Content-Disposition':'attachment; filename="aqua-history.csv"'})

app.mount('/',StaticFiles(directory=root/'static',html=True))
if __name__=='__main__':
    if '--no-browser' not in sys.argv:
        import threading
        threading.Timer(1.6,lambda:webbrowser.open(origin)).start()
    uvicorn.run(app,host='127.0.0.1',port=8765,access_log=False)

