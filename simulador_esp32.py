#!/usr/bin/env python3
# =================================================================
# SIMULADOR ESP32 - MONITORAMENTO DE UMIDADE COM MQTT
# =================================================================
# Este script simula o comportamento do ESP32, publicando dados
# de umidade via MQTT para o dashboard.
# =================================================================

import sys

# Verifica se paho-mqtt está instalado
try:
    import paho.mqtt.client as mqtt
except ImportError:
    print("=" * 60)
    print("ERRO: Biblioteca paho-mqtt não encontrada!")
    print("=" * 60)
    print("Instale com o comando:")
    print("  pip install paho-mqtt")
    print("ou")
    print("  pip install -r requirements.txt")
    print("=" * 60)
    sys.exit(1)

import json
import time
import random
from datetime import datetime

# --- Configurações do Broker MQTT ---
# Brokers públicos disponíveis (tente na ordem)
# IMPORTANTE: Use o mesmo broker que o dashboard está usando!

MQTT_BROKERS = [
    ("broker.emqx.io", 1883),      # EMQX (funciona melhor - mesmo do dashboard)
    ("test.mosquitto.org", 1883),  # Mosquitto (alternativa)
    ("broker.hivemq.com", 1883),   # HiveMQ (alternativa)
]

MQTT_TOPIC = "concrete/humidity/sensor001"
MQTT_CLIENT_ID = "ESP32_Simulator_001"

# Variável para armazenar o broker conectado
connected_broker = None

# --- Configurações de Simulação ---
PUBLISH_INTERVAL = 5  # Envia dados a cada 5 segundos
INITIAL_HUMIDITY = 85.0  # Umidade inicial (85%)
MIN_HUMIDITY = 30.0  # Umidade mínima (30%)
HUMIDITY_DROP_RATE = 0.1  # Redução de 0.1% por segundo (simula cura)

# Variáveis globais
current_humidity = INITIAL_HUMIDITY
start_time = time.time()

# =================================================================
# CALLBACKS MQTT
# =================================================================

def on_connect(client, userdata, flags, rc, properties=None):
    """Callback quando conecta ao broker (compatível com API v1 e v2)"""
    # Aceita tanto a assinatura antiga (rc) quanto nova (reason_code)
    reason_code = rc if rc is not None else (properties.reasonCode if properties else 0)
    
    if reason_code == 0:
        global connected_broker
        if connected_broker:
            print(f"[MQTT] ✓ Conectado ao broker {connected_broker[0]}:{connected_broker[1]}")
        else:
            print(f"[MQTT] ✓ Conectado ao broker")
        print(f"[MQTT] Publicando no tópico: {MQTT_TOPIC}")
    else:
        print(f"[MQTT] ✗ Falha na conexão. Código: {reason_code}")

def on_publish(client, userdata, mid, properties=None, reason_code=None):
    """Callback quando publica uma mensagem (compatível com API v1 e v2)"""
    pass  # Não precisa fazer nada

def on_disconnect(client, userdata, rc=None, properties=None):
    """Callback quando desconecta (compatível com API v1 e v2)"""
    # Aceita tanto a assinatura antiga quanto nova
    disconnect_code = rc if rc is not None else (properties.reasonCode if properties else 0)
    if disconnect_code != 0:
        print("[MQTT] ⚠ Desconexão inesperada.")

# =================================================================
# FUNÇÃO DE SIMULAÇÃO DE UMIDADE
# =================================================================

def simulate_humidity():
    """
    Simula a queda gradual de umidade (processo de cura do concreto).
    A umidade começa alta e vai diminuindo ao longo do tempo.
    """
    global current_humidity, start_time
    
    # Calcula o tempo decorrido
    elapsed_time = time.time() - start_time
    
    # Simula a queda de umidade (cura do concreto)
    # Reduz 0.1% por segundo, mas com pequenas variações aleatórias
    drop = HUMIDITY_DROP_RATE + random.uniform(-0.02, 0.02)
    current_humidity -= drop
    
    # Limita o valor mínimo (estabiliza quando atinge o limite)
    if current_humidity < MIN_HUMIDITY:
        # Quando atinge o mínimo, oscila levemente entre 30-35%
        current_humidity = MIN_HUMIDITY + random.uniform(0, 5)
    
    # Garante que está entre 0 e 100%
    current_humidity = max(0, min(100, current_humidity))
    
    return round(current_humidity, 1)

# =================================================================
# FUNÇÃO DE ENVIO DE DADOS
# =================================================================

def send_sensor_data(client):
    """Simula o envio de dados do sensor via MQTT"""
    global current_humidity
    
    # Verifica se está conectado
    if not client.is_connected():
        print("[ERRO] Cliente não está conectado. Tentando reconectar...")
        return False
    
    # Simula a leitura da umidade
    humidity = simulate_humidity()
    
    # Cria o JSON com os dados (mesmo formato do ESP32)
    data = {
        "sensor_id": "CONCRETE-001",
        "humidity": humidity,
        "timestamp": int(time.time() * 1000),  # Timestamp em milissegundos
        "analog_value": random.randint(1500, 3000)  # Valor analógico simulado
    }
    
    # Converte para JSON
    json_data = json.dumps(data)
    
    # Publica no tópico MQTT
    try:
        global connected_broker
        broker_info = f"{connected_broker[0]}:{connected_broker[1]}" if connected_broker else "desconhecido"
        
        result = client.publish(MQTT_TOPIC, json_data, qos=0)
        
        # Verifica o resultado (API v5 retorna diferente)
        if hasattr(result, 'rc'):
            # API antiga
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                timestamp = datetime.now().strftime("%H:%M:%S")
                print(f"[{timestamp}] ✓ Umidade: {humidity}% | Broker: {broker_info} | Tópico: {MQTT_TOPIC}")
                print(f"    📤 JSON enviado: {json_data}")
                return True
            else:
                print(f"[ERRO] Falha ao publicar. Código: {result.rc}")
                return False
        else:
            # API nova - result é um objeto diferente
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] ✓ Umidade: {humidity}% | Broker: {broker_info} | Tópico: {MQTT_TOPIC}")
            print(f"    📤 JSON enviado: {json_data}")
            return True
    except Exception as e:
        print(f"[ERRO] Exceção ao publicar: {e}")
        return False

# =================================================================
# FUNÇÃO PRINCIPAL
# =================================================================

def connect_to_broker():
    """Tenta conectar a um dos brokers disponíveis"""
    global connected_broker
    
    for broker_host, broker_port in MQTT_BROKERS:
        try:
            print(f"[MQTT] Tentando conectar a {broker_host}:{broker_port}...")
            
            # Cria o cliente MQTT (tenta usar API mais recente se disponível)
            try:
                # Tenta usar a API mais recente (v2) se disponível
                if hasattr(mqtt, 'CallbackAPIVersion'):
                    client = mqtt.Client(
                        client_id=MQTT_CLIENT_ID,
                        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                        clean_session=True
                    )
                else:
                    # Fallback para API antiga (v1)
                    client = mqtt.Client(client_id=MQTT_CLIENT_ID, clean_session=True)
            except (AttributeError, TypeError):
                # Fallback para API antiga se houver qualquer erro
                client = mqtt.Client(client_id=MQTT_CLIENT_ID, clean_session=True)
            
            # Configura os callbacks (compatível com ambas APIs)
            client.on_connect = on_connect
            client.on_publish = on_publish
            client.on_disconnect = on_disconnect
            
            # Tenta conectar com timeout
            client.connect(broker_host, broker_port, keepalive=60)
            client.loop_start()
            
            # Aguarda conexão (até 5 segundos)
            for _ in range(10):
                if client.is_connected():
                    connected_broker = (broker_host, broker_port)
                    return client
                time.sleep(0.5)
            
            # Se não conectou, tenta próximo broker
            client.loop_stop()
            client.disconnect()
            print(f"[MQTT] Timeout ao conectar a {broker_host}")
            
        except Exception as e:
            print(f"[MQTT] Erro ao conectar a {broker_host}: {e}")
            continue
    
    return None

def main():
    """Função principal do simulador"""
    global connected_broker
    
    print("=" * 60)
    print("SIMULADOR ESP32 - Monitor de Umidade do Concreto")
    print("=" * 60)
    print(f"Tópico: {MQTT_TOPIC}")
    print(f"Intervalo de envio: {PUBLISH_INTERVAL} segundos")
    print(f"Umidade inicial: {INITIAL_HUMIDITY}%")
    print("=" * 60)
    print()
    
    # Tenta conectar a um dos brokers
    client = connect_to_broker()
    
    if client is None:
        print("[ERRO] Não foi possível conectar a nenhum broker MQTT.")
        print("Verifique sua conexão com a internet.")
        print("\nBrokers testados:")
        for broker_host, broker_port in MQTT_BROKERS:
            print(f"  - {broker_host}:{broker_port}")
        return
    
    print()
    print("Simulador iniciado! Pressione Ctrl+C para parar.")
    print()
    
    # Loop principal - envia dados periodicamente
    try:
        consecutive_errors = 0
        while True:
            if not client.is_connected():
                print("[ERRO] Conexão perdida. Tentando reconectar...")
                client.loop_stop()
                client.disconnect()
                client = connect_to_broker()
                if client is None:
                    print("[ERRO] Não foi possível reconectar. Encerrando...")
                    break
                consecutive_errors = 0
            else:
                if send_sensor_data(client):
                    consecutive_errors = 0
                else:
                    consecutive_errors += 1
                    if consecutive_errors >= 3:
                        print("[ERRO] Muitos erros consecutivos. Verificando conexão...")
                        if not client.is_connected():
                            client = connect_to_broker()
                            if client is None:
                                break
            
            time.sleep(PUBLISH_INTERVAL)
            
    except KeyboardInterrupt:
        print()
        print("Interrompido pelo usuário.")
    
    finally:
        # Desconecta
        if client:
            client.loop_stop()
            if client.is_connected():
                client.disconnect()
            print("[MQTT] Desconectado do broker.")

if __name__ == "__main__":
    main()

