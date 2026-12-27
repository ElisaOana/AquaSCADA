"""Run against the local demo only. Resets the simulator and adds test events."""
import io, json, time, urllib.request as http, threading
import server
import paho.mqtt.client as mqtt
from websockets.sync.client import connect
from openpyxl import load_workbook
url=server.origin
from http.cookiejar import CookieJar
http.install_opener(http.build_opener(http.HTTPCookieProcessor(CookieJar())))
def call(key,body=None):
    data=json.dumps(body).encode() if body else b''
    return json.load(http.urlopen(http.Request(url+key,data=data,
        headers={'Origin':url,'Content-Type':'application/json'}),timeout=5))

if __name__=='__main__':
    from pymodbus.client import ModbusTcpClient
    with ModbusTcpClient('127.0.0.1',port=15020) as c:
        result=c.read_input_registers(0,count=10,slave=1)
        assert len(result.registers)==10 and 50<=result.registers[0]<=950
        assert c.write_register(0,1,slave=1).isError()
    print('Modbus OK')
    keys=dict(line.split() for line in (server.root/'access.local').read_text().splitlines())
    for name in ('','Operator','Admin'):
        if name:call('/session',dict(name=name,password=keys[name]))
        if name=='Admin':break
        if name:call('/control/auto')
        try:call('/control/reset')
        except http.HTTPError as ex:assert ex.code==403
        else:raise AssertionError('role')
    print('Roles OK')
    received=threading.Event()
    messages={}
    def capture(client,userdata,msg):
        messages[msg.topic]=json.loads(msg.payload)
        if 'aqua/telemetry' in messages and 'aqua/alarms' in messages: received.set()
    m=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    m.on_message=capture
    m.connect('127.0.0.1',18883)
    m.subscribe('aqua/#')
    m.loop_start()
    assert received.wait(6) and 'levels' in messages['aqua/telemetry']
    m.disconnect()
    m.loop_stop()
    print('Independent MQTT subscriber OK')
    try:
        call('/control/reset')
        with connect(url.replace('http','ws')+'/live',origin=url) as ws:
            state=json.loads(ws.recv(timeout=4))
            assert state['mqtt'] and state['mode']=='PID',state
            assert call('/pid',dict(kp=7,ki=.3,kd=1))['gains']==[7,.3,1]
            call('/control/filter')
            for _ in range(6):
                if json.loads(ws.recv(timeout=3))['alarms']: break
            else: raise AssertionError('Alarm missing')
            assert call('/control/ack')['ack']
            call('/control/filter')
            call('/control/auto')
            call('/control/manual')
            call('/control/1')
            call('/control/pause')
            time.sleep(.6)
            assert call('/control/pause')['paused']==False
            print('WebSocket, PID, alarms, manual controls OK')
        assert b'target_pct' in http.urlopen(url+'/history.csv').read(200)
        book=load_workbook(io.BytesIO(http.urlopen(url+'/history.xlsx',timeout=90).read()),read_only=True)
        for sheet in book:
            print(sheet.title,next(sheet.values))
            assert next(sheet.iter_rows(min_row=2,values_only=True))
        book.close()
    finally: call('/control/reset')

