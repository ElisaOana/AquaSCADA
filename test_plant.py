import unittest
from plant import Plant

class Tests(unittest.TestCase):
    def test_balance(self):
        p=Plant()
        for i in range(12000):
            if i%1000==0: p.faults.symmetric_difference_update({'filter'})
            before=sum(p.v)
            p.step()
            self.assertAlmostEqual(sum(p.v)-before,(p.q[0]-p.q[3])*.25)
            for v,cap in zip(p.v,p.capacity): self.assertTrue(.05*cap-1e-8<=v<=.95*cap+1e-8)
            self.assertGreaterEqual(min(p.mass),0)

    def test_pid(self):
        p=Plant()
        self.assertEqual(p.read()['mode'],'PID')
        for target in (70,50,80,35):
            p.target=target
            for _ in range(2400):
                p.step()
                self.assertTrue(0<=p.output<=100)
            self.assertAlmostEqual(p.read()['levels'][2],target,delta=1)

    def test_auto(self):
        p=Plant()
        p.pid=False
        for _ in range(3000):p.step()
        self.assertTrue(64<=p.read()['levels'][2]<=76)
        p.faults.add('pump')
        p.step()
        self.assertEqual(p.q[1],0)
        self.assertTrue(p.messages)
        p.faults.clear()
        p.step()
        self.assertFalse(p.messages)

    def test_manual(self):
        p=Plant()
        p.auto=False
        p.request=[False]*4
        p.step()
        self.assertEqual(p.q,[0]*4)
        p.paused=True
        before=p.read()
        p.step()
        self.assertEqual(before,p.read())

if __name__=='__main__': unittest.main()


