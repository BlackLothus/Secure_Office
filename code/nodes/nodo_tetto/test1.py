# main.py
import time
import random
import ujson
from wifi_manager import WiFiManager
from mqtt_manager import MQTTManager
from Button import Button
from machine import WDT


# ==========================================
# CONFIGURAZIONE
# ==========================================
WIFI_SSID = "test"
WIFI_PASS = "12345678"

MQTT_BROKER = "172.19.148.28"
MQTT_PORT = 1883
MQTT_CLIENT_ID = "Esp32_mittente"

MQTT_TOPIC_DATA = "iot37/corso/controllo_dht"
MQTT_TOPIC_COMMAND = "iot37/corso/comando"

wdt = WDT(timeout=5000)

# Variabile globale per gestire lo stop tramite callback
stop_requested = False

def resetting(irq):
    machine.reset()

button = Button(18,+1,200)
button.set_handler(resetting,11)


def on_message_received(topic, msg):
    """Callback attivata quando arriva un messaggio sul topic dei comandi."""
    global stop_requested
    try:
        testo = msg.decode().strip().upper()
        print(f"\n[CALLBACK] Messaggio ricevuto su {topic.decode()}: {testo}")
        if testo == "STOP":
            stop_requested = True
    except Exception as e:
        print(f"[CALLBACK ERROR] {e}")

def avvio_completo():
    global stop_requested
    print("\n" + "="*40)
    print("   ESP32-S3: SISTEMA IN AVVIO")
    print("="*40 + "\n")

    # 1. CONNESSIONE WI-FI
    wdt.feed()
    print("[1/3] Connessione alla rete Wi-Fi...")
    wifi = WiFiManager(ssid=WIFI_SSID, password=WIFI_PASS)
    wifi.connect()
    print("[OK] Wi-Fi connesso!")
    wdt.feed()

    # 2. CONNESSIONE MQTT
    print("[2/3] Connessione al broker MQTT...")
    wdt.feed()
    mqtt = MQTTManager(
        client_id=MQTT_CLIENT_ID,
        broker=MQTT_BROKER,
        port=MQTT_PORT
    )
    mqtt.connect()
    print("[OK] MQTT connesso!")
    wdt.feed()

    # 3. ISCRIZIONE (SUBSCRIBE) AL TOPIC COMANDI
    print(f"[EXTRA] Iscrizione al topic: {MQTT_TOPIC_COMMAND}")
    mqtt.subscribe(MQTT_TOPIC_COMMAND, on_message_received)
    print("[OK] Subscribe completata!")

    print("\n" + "*"*40)
    print("   TUTTO FUNZIONA! SISTEMA ATTIVO")
    print("*"*40 + "\n")
    wdt.feed()

    # --- LOOP DI LAVORO ---
    count = 0
    while not stop_requested:
        try:
            print(f"\n[LOG] Ciclo {count} - Misurazione...")
            
            # Simulazione dati
            temp = random.uniform(0, 50)
            hum = random.uniform(0, 100)
            
            # Creazione Payload JSON
            payload = ujson.dumps({
                "temp": round(temp, 1),
                "humidity": round(hum, 1)
            })
            
            # Pubblicazione
            mqtt.publish(MQTT_TOPIC_DATA, payload)
            print(f"Dati inviati: {payload}")

            # --- ATTESA NON BLOCCANTE (CONTROLLO COMANDI) ---
            print("[LOG] In attesa di 10 secondi (ascolto comandi in corso...)")
            for _ in range(20):
                wdt.feed()
                # Controlliamo se sono arrivati messaggi (fondamentale per la callback)
                mqtt.client.check_msg()
                
                if stop_requested:
                    break
                
                time.sleep(0.1)
            
            count += 1

        except Exception as e:
            print(f"[ERRORE NEL LOOP] {e}")
            time.sleep(5)

    # --- FINE PROGRAMMA ---
    print("\n" + "!"*40)
    print("   COMANDO STOP RICEVUTO. CHIUSURA...")
    print("!"*40 + "\n")
    mqtt.disconnect()
    print("Sistema arrestato correttamente.")

# =================================================================
# ESECUZIONE DIRETTA
# Questo comando assicura che il codice parta sia se clicchi 'Run' su 
# Thonny, sia se 'boot.py' fa 'import main'.
# =================================================================
avvio_completo()