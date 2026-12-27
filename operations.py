"""Supervisory controls for the local educational model only."""
from datetime import datetime
import json
from fastapi import HTTPException
from pydantic import BaseModel,Field

class Settings(BaseModel):
    low:int=Field(default=12,ge=6,le=34)
    high:int=Field(default=90,ge=81,le=94)
    enabled:bool=False
    start:str=Field(default='08:00',pattern=r'^([01]\d|2[0-3]):[0-5]\d$')
    stop:str=Field(default='18:00',pattern=r'^([01]\d|2[0-3]):[0-5]\d$')

class Operations:
    def __init__(self,db,p,meter):
        self.db,self.p,self.meter=db,p,meter
        db.execute('CREATE TABLE IF NOT EXISTS operations (id INTEGER PRIMARY KEY,state TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS audit (stamp,actor,action,detail)')
        row=db.execute('SELECT state FROM operations WHERE id=1').fetchone()
        data=json.loads(row[0]) if row else {}
        self.cfg=Settings(**data.get('config',{}))
        self.hold=data.get('hold','')
        self.inhibit=data.get('inhibit',False)
        self.previous=None
        self.limits()
        if self.hold or self.inhibit:self.freeze()
        self.tick(datetime.now())

    def audit(self,actor,action,detail=''):
        self.db.execute('INSERT INTO audit VALUES (?,?,?,?)',
            (datetime.now().astimezone().isoformat(timespec='seconds'),actor,action,str(detail)))
        self.db.commit()

    def state(self):
        return dict(hold=self.hold,inhibit=self.inhibit,config=self.cfg.model_dump())

    def persist(self):
        self.db.execute('INSERT OR REPLACE INTO operations VALUES (1,?)',(json.dumps(self.state()),))
        self.db.commit()

    def limits(self):
        self.p.low,self.p.high=self.cfg.low,self.cfg.high
        self.p.evaluate()

    def freeze(self):
        self.p.paused=True
        self.p.request=[False]*4
        self.p.q=[0.]*4
        self.p.dp=self.p.output=self.meter.kw=0.
        self.p.tracking=True
        if self.hold=='stop':self.p.messages.add('E-STOP')

    def switch(self,key,actor):
        if key=='release':
            if not self.hold:raise HTTPException(409)
            self.hold=''
            self.p.messages.discard('E-STOP')
        elif key=='resume':
            if self.hold:raise HTTPException(409)
            self.inhibit=False
            self.p.paused=False
        else:
            if key=='maintenance' and self.hold:raise HTTPException(409)
            self.hold=key
            self.inhibit=True
            self.freeze()
        self.persist()
        self.audit(actor,key)

    def tick(self,now):
        c=self.cfg
        if not c.enabled:return
        t=now.strftime('%H:%M')
        run=c.start<=t<c.stop if c.start<c.stop else t>=c.start or t<c.stop
        if run==self.previous:return
        self.previous=run
        if self.hold or self.inhibit:return
        self.p.paused=not run
        self.audit('Scheduler','run' if run else 'pause')

    def configure(self,c,actor):
        if c.start==c.stop:raise HTTPException(422)
        if c.enabled and (not self.cfg.enabled or (c.start,c.stop)!=(self.cfg.start,self.cfg.stop)):
            self.previous=None
        self.cfg=c
        self.limits()
        if self.hold:self.freeze()
        self.persist()
        self.audit(actor,'settings',c.model_dump_json())
        self.tick(datetime.now())
