import asyncio, time, secrets, csv, io, os
from datetime import datetime
from fastapi import HTTPException, Response, Request
from pymodbus.server import ModbusTcpServer
from pymodbus.datastore import ModbusServerContext, ModbusSlaveContext, ModbusSequentialDataBlock

class Meter:
    def __init__(self):
        self.seconds=self.volume=self.energy=self.normal=self.error=self.auto=0.
        self.kw=0.
    def step(self,p,dt):
        self.kw=.75*p.q[1]/1.5+.55*p.q[2]/1.35
        self.energy+=self.kw*dt/3600
        self.volume+=p.q[3]*dt/1000
        self.seconds+=dt
        if not p.messages: self.normal+=dt
        if p.auto:
            self.auto+=dt
            self.error+=abs(100*p.v[2]/p.capacity[2]-p.target)*dt
    def read(self):
        return dict(kW=round(self.kw,3),kWh=round(self.energy,5),m3=round(self.volume,5),
            specific=round(self.energy/self.volume,3) if self.volume else None,
            normal=round(100*self.normal/self.seconds,1) if self.seconds else None,
            mae=round(self.error/self.auto,2) if self.auto else None)

meter=Meter()
window=Meter()
block=ModbusSequentialDataBlock(1,[0]*10)
class ReadOnly(ModbusSlaveContext):
    def validate(self,fc,address,count=1):
        return fc==4 and super().validate(fc,address,count)
    def setValues(self,*args): raise ValueError('Read only')
slave=ReadOnly(ir=block)
def registers(p):
    x=p.read()
    block.setValues(1,[round(v*10) for v in x['levels']]+[round(x['flows'][3]*10),round(x['pressure']*100),
        p.target,round(x['output']*10),len(p.messages),round(meter.kw*1000),int(p.paused)])
async def start_modbus():
    server=ModbusTcpServer(ModbusServerContext(slaves={1:slave},single=False),address=('127.0.0.1',15020))
    await server.serve_forever(background=True)
    return server

def save(db):
    if not window.seconds:return
    v=window.read()
    db.execute('INSERT INTO reports VALUES (?,?,?,?,?,?,?)',(datetime.now().astimezone().isoformat(timespec='seconds'),
        round(window.seconds,2),v['kWh'],v['m3'],v['specific'],v['normal'],v['mae']))
    db.commit()
    window.__init__()

sessions={}
def role(req):
    key=req.cookies.get('aqua','')
    name,expiry=sessions.get(key,('',0))
    return name if time.monotonic()<expiry else ''
def require(req,admin=False):
    if role(req) not in (['Admin'] if admin else ['Admin','Operator']):raise HTTPException(403)

def routes(app,root,origin):
    path=root/'access.local'
    if not path.exists():
        with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as f:
            for name in ('Admin','Operator'): print(name,secrets.token_urlsafe(16),file=f)
    keys=dict(line.split() for line in path.read_text().splitlines())
    @app.get('/session')
    async def current(request:Request):return role(request)
    @app.post('/session')
    async def login(request:Request,response:Response):
        if request.headers.get('origin')!=origin:raise HTTPException(403)
        body=await request.json()
        if body.get('logout'):
            sessions.pop(request.cookies.get('aqua',''),None)
            response.delete_cookie('aqua')
            return ''
        name=body.get('name')
        if name not in ('Admin','Operator') or not secrets.compare_digest(keys[name].encode(),str(body.get('password')).encode()):
            raise HTTPException(401)
        token=secrets.token_urlsafe(32)
        sessions[token]=(name,time.monotonic()+28800)
        response.set_cookie('aqua',token,httponly=True,samesite='strict',max_age=28800)
        return name
    @app.get('/reports.csv')
    async def reports():
        buf=io.StringIO()
        out=csv.writer(buf)
        out.writerow(['end_time','duration_s','kWh','m3','kWh_per_m3','alarm_free_pct','MAE_pp'])
        out.writerows(app.state.db.execute('SELECT * FROM reports ORDER BY rowid DESC'))
        return Response(buf.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="reports.csv"'})

