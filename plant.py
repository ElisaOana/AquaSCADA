"""Accelerated teaching model. No connections to physical equipment."""
from math import sin, exp

class Plant:
    low,high=12,90
    capacity = (120, 100, 150)  # litres
    def __init__(self):
        self.v = [78., 52., 102.]
        self.mass = [v*c for v,c in zip(self.v,[22., 3., 1.])]
        self.time = 0.
        self.auto = True
        self.pid = True
        self.kp, self.ki, self.kd = 8., .32, .8
        self.integral = 64.
        self.previous = 68.
        self.slope = 0.
        self.output = 0.
        self.tracking = False
        self.request = [True]*4
        self.faults = set()
        self.target = 70
        self.paused = False
        self.q = [0.]*4
        self.dp = 0.
        self.temp = 19.
        self.messages = set()

    def step(self, dt=0.25):
        if self.paused: return
        self.time += dt
        self.temp = 19 + 1.4*sin(self.time/240)
        level = [100*v/c for v,c in zip(self.v,self.capacity)]
        if self.auto:
            for i,sp in enumerate([65,60,self.target]):
                if level[i] <= sp-5: self.request[i] = True
                elif level[i] >= sp+5: self.request[i] = False
            self.request[3] = True
        block = 'filter' in self.faults
        rates = [1.65, 0.21 if block else 1.5, 1.35, 0.86+0.12*sin(self.time/30)]
        # Derivative on measurement, filtered over 1 s to avoid setpoint kick.
        self.slope += dt/(1+dt)*((level[2]-self.previous)/dt-self.slope)
        self.previous = level[2]
        regulate = self.auto and self.pid
        if regulate:
            error = self.target-level[2]
            pd = self.kp*error-self.kd*self.slope
            if self.tracking:
                self.integral = max(0.,min(100.,self.output-pd))
                self.tracking = False
            cmd = pd+self.integral
            rates[2] *= max(0.,min(100.,cmd))/100
            self.request[2] = rates[2]>0
        else:
            self.tracking = True
        q = []
        # Flow limits use the start of the step, so no vessel can overfill or run dry.
        for i,r in enumerate(rates):
            if not self.request[i] or (i==1 and 'pump' in self.faults): r=0.
            if i>0: r=min(r,max(0,self.v[i-1]-.05*self.capacity[i-1])/dt)
            if i<3: r=min(r,max(0,.95*self.capacity[i]-self.v[i])/dt)
            q.append(r)
        self.dp = (1.85 if block else .42)*q[1]/rates[1]
        self.q = q
        self.output = q[2]*100/1.35
        if regulate:
            # Freeze integration in the direction of saturation or starvation.
            if (error>0 and cmd<100 and q[2]>=rates[2]-1e-8) or (error<0 and cmd>0):
                self.integral=max(0.,min(100.,self.integral+self.ki*dt*error))
        # Suspended solids in mg, with ideal mixing and 88% removal across F-01.
        c = [22.] + [m/v for m,v in zip(self.mass,self.v)]
        for i in range(3):
            incoming = q[i]*c[i]*(.12 if i==1 else 1.)
            self.mass[i] += dt*(incoming-q[i+1]*c[i+1])
            self.v[i] += dt*(q[i]-q[i+1])
        self.mass[0] *= exp(-.005*dt)  # simplified settling
        self.messages = set()
        self.evaluate()

    def evaluate(self):
        self.messages=set()
        if "filter" in self.faults: self.messages.add('F-01 · Filtru colmatat')
        if 'pump' in self.faults: self.messages.add('P-01 · Defecțiune pompă')
        for i,(v,cap) in enumerate(zip(self.v,self.capacity),1):
            if v/cap <= self.low/100: self.messages.add(f'T-0{i} · Nivel scăzut')
            if v/cap >= self.high/100: self.messages.add(f'T-0{i} · Nivel ridicat')

    def read(self):
        return dict(pid=self.pid,gains=[self.kp,self.ki,self.kd],output=round(self.output,1),
            mode=('PID' if self.pid else 'AUTO') if self.auto else 'MANUAL',t=round(self.time,2),levels=[round(100*v/c,1) for v,c in zip(self.v,self.capacity)],
            solids=[round(m/v,2) for m,v in zip(self.mass,self.v)],flows=[round(q*60,2) for q in self.q],
            pressure=round(self.dp,2),temp=round(self.temp,1),auto=self.auto,request=self.request,
            paused=self.paused,target=self.target,faults=sorted(self.faults),alarms=sorted(self.messages))
