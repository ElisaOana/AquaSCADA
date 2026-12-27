import sys,sqlite3,unittest
from datetime import datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'.runtime'))
from plant import Plant
from station import Meter
from operations import Operations,Settings

class Tests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.p=p=Plant()
        self.m=m=Meter()
        self.o=Operations(self.db,p,m)

    def test_energy(self):
        self.p.q=[0,1.5,1.35,1]
        self.m.step(self.p,3600)
        self.assertAlmostEqual(self.m.energy,1.3)
        self.assertAlmostEqual(self.m.volume,3.6)
        self.assertEqual(self.m.read()['specific'],.361)

    def test_faults(self):
        self.p.faults={'pump','filter'}
        self.p.step()
        self.assertEqual(len(self.p.messages),2)
        self.assertEqual(self.p.q[1],0)
        self.p.faults.remove('pump')
        self.p.step()
        self.assertEqual(self.p.q[1],.21)

    def test_pid_gains(self):
        for kp,ki,kd in [(5,.2,0),(8,.32,.8),(12,.6,2)]:
            p=Plant()
            p.kp,p.ki,p.kd=kp,ki,kd
            p.target=55
            for _ in range(2400):p.step()
            self.assertAlmostEqual(p.read()['levels'][2],55,delta=2)

    def test_schedule(self):
        self.o.cfg=Settings(enabled=True,start='22:00',stop='05:00')
        for h,paused in [(21,True),(22,False),(0,False),(5,True)]:
            self.o.tick(datetime(2026,1,1,h))
            self.assertEqual(self.p.paused,paused)

    def test_latch(self):
        self.p.step()
        self.o.switch('maintenance','Admin')
        self.o.switch('stop','Operator')
        self.o.configure(Settings(enabled=True),'Admin')
        self.assertEqual(sum(self.p.q),0)
        o=Operations(self.db,Plant(),Meter())
        self.assertTrue(o.p.paused)
        o.switch('release','Admin')
        o.tick(datetime(2026,1,1,9))
        self.assertTrue(o.p.paused)
        o.switch('resume','Operator')
        self.assertFalse(o.p.paused)
        self.assertEqual(self.db.execute("SELECT actor FROM audit WHERE action='stop'").fetchone()[0],'Operator')

    def test_threshold(self):
        self.p.v[0]=24
        self.o.configure(Settings(low=21),'Admin')
        self.assertIn('T-01 · Nivel scăzut',self.p.messages)

if __name__=='__main__':unittest.main()
