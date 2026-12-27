"""Loopback-only MQTT: publish measurements and alarms, never accept actuator commands."""
import json, time, asyncio, logging
from amqtt.broker import Broker
from paho.mqtt import client as mqtt

class Telemetry:
    def __init__(self):
        self.broker = self.client = None
        self.last = -100.
        self.count = 0

    async def start(self):
        try:
            b = Broker({'listeners':{'default':{'type':'tcp','bind':'127.0.0.1:18883'}},
                'plugins':{'amqtt.plugins.authentication.AnonymousAuthPlugin':{'allow_anonymous':True}}})
            await b.start()
            self.broker=b
            client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,client_id='aqua-monitor')
            self.client=client
            def connected(c,userdata,flags,reason,properties):
                if not reason.is_failure: c.subscribe('aqua/telemetry')
            def received(c,userdata,msg):
                self.last=time.monotonic()
                self.count+=1
            client.on_connect=connected
            client.on_message=received
            client.connect_async('127.0.0.1',18883)
            client.loop_start()
        except Exception:
            logging.exception('MQTT unavailable. HTTP and WebSocket remain active.')

    def send(self,x):
        if self.client and self.client.is_connected():
            self.client.publish('aqua/telemetry',json.dumps(x))
            self.client.publish('aqua/alarms',json.dumps(x['alarms']),retain=True)

    def state(self):
        return {'mqtt':time.monotonic()-self.last<3,'packets':self.count}

    async def stop(self):
        if self.client:
            self.client.disconnect()
            await asyncio.to_thread(self.client.loop_stop)
        if self.broker: await self.broker.shutdown()

