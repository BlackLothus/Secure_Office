import asyncio
from wifi_manager import WiFiManager
from mqtt_manager import MQTTManager

class ConnectionOrchestrator:
    def __init__(self, ssid, password, broker, topic):
        # Qui riceviamo esattamente 4 parametri (più self)
        self.ssid = ssid
        self.password = password
        self.broker = broker
        self.topic = topic
        self.wifi = WiFiManager()
        self.mqtt = MQTTManager()

    async def wifi_task(self):
        print("[WIFI] Avvio tentativo connessione...")
        self.wifi.wlan.active(True)
        self.wifi.wlan.connect(self.ssid, self.password)
        while not self.wifi.is_connected():
            print("[WIFI] In attesa di connessione...")
            await asyncio.sleep(2)
        print("[WIFI] Connesso con successo!")

    async def mqtt_task(self):
        # Aspetta che il Wi-Fi sia pronto prima di procedere
        while not self.wifi.is_connected():
            await asyncio.sleep(1)
        
        print("[MQTT] Wi-Fi OK. Tentativo connessione al broker...")
        successo = False
        while not successo:
            try:
                # Usa i parametri passati nel costruttore
                self.mqtt.connect(self.broker, 1883, "ESP32_S3", "", "", self.topic)
                print("[MQTT] Connesso al Broker!")
                successo = True
            except Exception as e:
                print(f"[MQTT] Errore: {e}. Riprovo tra 5 secondi...")
                await asyncio.sleep(5)

    async def run_all(self, app_task):
        # Avvia Wi-Fi, MQTT e la tua logica insieme
        await asyncio.gather(
            self.wifi_task(),
            self.mqtt_task(),
            app_task()
        )

async def start(ssid, password, broker, topic, app_task):
    # Qui creiamo l'oggetto passando i 4 parametri necessari
    orchestrator = ConnectionOrchestrator(ssid, password, broker, topic)
    await orchestrator.run_all(app_task)