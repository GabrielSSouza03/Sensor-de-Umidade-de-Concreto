# 🏗️ Monitor de Cura do Concreto - Sistema IoT com MQTT

Sistema completo de monitoramento em tempo real da umidade do concreto durante o processo de cura, utilizando MQTT para comunicação e um dashboard web moderno e responsivo.

## 📋 Descrição

Este projeto implementa uma solução IoT para monitorar a umidade do concreto durante o processo de cura. O sistema simula um sensor que envia dados via MQTT, e um dashboard web exibe essas informações em tempo real com gráficos, medidores e alertas.

### Características Principais

- ✅ **Simulação completa** - Funciona sem hardware físico
- ✅ **Tempo real** - Atualização automática a cada 5 segundos
- ✅ **Dashboard moderno** - Interface responsiva com Tailwind CSS
- ✅ **Gráficos interativos** - Histórico de umidade com Chart.js
- ✅ **Alertas automáticos** - Notificações quando a umidade está alta
- ✅ **MQTT** - Protocolo padrão para IoT

## 🚀 Início Rápido

### Pré-requisitos

- Python 3.6 ou superior
- Navegador moderno (Chrome, Firefox, Edge)
- Conexão com internet

### Instalação e Execução

#### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

ou

```bash
pip install paho-mqtt
```

#### 2. Executar o Simulador

```bash
python3 simulador_esp32.py
```

Você verá uma saída similar a:

```
============================================================
SIMULADOR ESP32 - Monitor de Umidade do Concreto
============================================================
Broker MQTT: broker.emqx.io:1883
Tópico: concrete/humidity/sensor001
Intervalo de envio: 5 segundos
Umidade inicial: 85.0%
============================================================

[MQTT] ✓ Conectado ao broker broker.emqx.io:1883
Simulador iniciado! Pressione Ctrl+C para parar.

[19:15:08] ✓ Umidade: 84.2% | Broker: broker.emqx.io:1883 | Tópico: concrete/humidity/sensor001
    📤 JSON enviado: {"sensor_id":"CONCRETE-001","humidity":84.2,...}
```

#### 3. Abrir o Dashboard

1. **Deixe o simulador rodando** (não feche o terminal)
2. Abra o arquivo `dashboard.html` no seu navegador
3. O dashboard se conectará automaticamente ao broker MQTT
4. Os dados serão atualizados em tempo real!

#### 4. Parar o Sistema

Pressione `Ctrl+C` no terminal onde o simulador está rodando.

## 📁 Estrutura do Projeto

```
projetoIOT/
├── dashboard.html          # Dashboard web (interface principal)
├── simulador_esp32.py      # Simulador Python (publica dados MQTT)
├── sensorUmidade.c++       # Código para ESP32 (alternativa ao simulador)
├── requirements.txt        # Dependências Python
└── README.md              # Este arquivo
```

## 🔧 Componentes do Sistema

### 1. Simulador Python (`simulador_esp32.py`) - Recomendado para Testes

Simula o comportamento de um sensor ESP32, publicando dados de umidade via MQTT.

**Funcionalidades:**
- Conecta automaticamente a um broker MQTT público
- Simula a queda gradual de umidade (processo de cura)
- Publica dados em formato JSON a cada 5 segundos
- Reconexão automática em caso de falha
- Suporte a múltiplos brokers (fallback automático)

**Configuração:**
- Broker padrão: `broker.emqx.io:1883`
- Tópico: `concrete/humidity/sensor001`
- Intervalo: 5 segundos

### 2. Código ESP32 (`sensorUmidade.c++`) - Para Hardware Real

Código para ESP32 que lê dados de um sensor de umidade e publica via MQTT.

**Funcionalidades:**
- Leitura de sensor analógico (GPIO 34)
- Publicação de dados via MQTT
- Simulação de umidade (quando sensor não disponível)
- Reconexão automática WiFi e MQTT

**Requisitos:**
- ESP32 (qualquer modelo)
- Arduino IDE com suporte para ESP32
- Bibliotecas: `PubSubClient`, `ArduinoJson`
- Sensor de umidade (opcional - pode usar simulação)

**Configuração:**
1. Edite as credenciais WiFi no código
2. Configure o broker MQTT (padrão: `broker.emqx.io`)
3. Faça upload para o ESP32

**Nota:** Se não tiver hardware, use o simulador Python acima.

### 2. Dashboard Web (`dashboard.html`)

Interface web moderna e responsiva para visualização dos dados.

**Funcionalidades:**
- Medidor circular (gauge) com umidade atual
- Gráfico de histórico de umidade
- Alertas quando umidade > 75%
- Status de conexão MQTT em tempo real
- Tempo decorrido de monitoramento
- Design responsivo (mobile-friendly)

**Tecnologias:**
- Tailwind CSS (estilização)
- Chart.js (gráficos)
- MQTT.js (comunicação MQTT via WebSocket)

## 📡 Protocolo MQTT

### Formato dos Dados

O simulador publica dados no formato JSON:

```json
{
  "sensor_id": "CONCRETE-001",
  "humidity": 82.6,
  "timestamp": 1234567890,
  "analog_value": 2500
}
```

### Configuração do Broker

O sistema está configurado para usar brokers MQTT públicos:

**Simulador (MQTT padrão - porta 1883):**
1. `broker.emqx.io:1883` (padrão)
2. `test.mosquitto.org:1883` (fallback)
3. `broker.hivemq.com:1883` (fallback)

**Dashboard (WebSocket - portas diferentes):**
1. `wss://broker.emqx.io:8084/mqtt` (padrão)
2. `wss://test.mosquitto.org:8081` (fallback)
3. `wss://broker.hivemq.com:8000/mqtt` (fallback)

**Tópico:** `concrete/humidity/sensor001`

> **Nota:** O simulador usa MQTT na porta 1883, enquanto o dashboard usa WebSocket (wss://) em portas diferentes. Isso é normal - navegadores precisam de WebSocket para se conectar a brokers MQTT.

## 🎯 Funcionalidades do Dashboard

### Medidor de Umidade (Gauge)
- Exibe a umidade atual em tempo real
- Cores indicam o status:
  - 🟢 Verde: Umidade normal (< 75%)
  - 🟡 Amarelo: Atenção (50-75%)
  - 🔴 Vermelho: Alerta (> 75%)

### Gráfico Histórico
- Mostra a evolução da umidade ao longo do tempo
- Atualiza automaticamente a cada nova leitura
- Mantém os últimos 50 pontos

### Alertas
- Alerta crítico quando umidade > 75%
- Indica "CURA LENTA" no status

### Status do Sistema
- **Estado da Cura:** Normal ou Alerta
- **Tempo Decorrido:** Desde o início do monitoramento
- **Umidade Limite:** 30% (meta de cura)
- **Conexão Módulo:** Status da conexão MQTT

## 🔍 Troubleshooting

### Problema: Simulador não conecta ao broker

**Solução:**
1. Verifique sua conexão com a internet
2. Verifique se há firewall bloqueando a porta 1883
3. O simulador tentará automaticamente outros brokers

**Logs esperados:**
```
[MQTT] Tentando conectar a broker.emqx.io:1883...
[MQTT] ✓ Conectado ao broker broker.emqx.io:1883
```

### Problema: Dashboard não recebe dados

**Solução:**
1. ✅ Certifique-se de que o simulador está rodando
2. ✅ Abra o console do navegador (F12) e verifique os logs
3. ✅ Verifique se ambos estão usando o mesmo broker
4. ✅ Verifique se o tópico é o mesmo: `concrete/humidity/sensor001`

**Logs esperados no console (F12):**
```
✅ Conectado ao broker MQTT!
📡 Broker: wss://broker.emqx.io:8084/mqtt
📋 Inscrito no tópico: concrete/humidity/sensor001
📨 ===== MENSAGEM RECEBIDA =====
💧 Atualizando umidade para: 82.6%
```

## 📊 Simulação da Cura do Concreto

O simulador implementa uma simulação realista do processo de cura:

- **Umidade inicial:** 85%
- **Taxa de redução:** ~0.1% por segundo
- **Umidade mínima:** 30% (estabiliza quando atinge)
- **Variação:** Pequenas oscilações aleatórias para realismo

Isso simula o comportamento real do concreto, onde a umidade diminui gradualmente durante a cura até atingir um nível estável.

## 🛠️ Desenvolvimento

### Modificar o Intervalo de Envio

No arquivo `simulador_esp32.py`:

```python
PUBLISH_INTERVAL = 5  # (em segundos)
```

### Modificar o Tópico MQTT

**No simulador (`simulador_esp32.py`):**
```python
MQTT_TOPIC = "concrete/humidity/sensor001"  # Altere aqui
```

**No dashboard (`dashboard.html`):**
```javascript
const MQTT_CONFIG = {
    topic: 'concrete/humidity/sensor001',  // Altere aqui
    // ...
};
```

### Modificar o Limite de Alerta

No arquivo `dashboard.html`:

```javascript
const ALERT_THRESHOLD = 75;  
```

## 📝 Notas Importantes

- ⚠️ **Brokers públicos:** Os brokers usados são públicos e podem ter limitações. Para produção, use um broker próprio.
- 🔒 **Segurança:** Para produção, implemente autenticação MQTT e use TLS/SSL.
- 📱 **Compatibilidade:** O dashboard funciona em navegadores modernos (Chrome, Firefox, Edge, Safari).
- 🐍 **Python:** Funciona em Windows, Linux e macOS.

## 🎓 Conceitos Aprendidos

Este projeto demonstra:

- **MQTT:** Protocolo de mensageria para IoT
- **WebSocket:** Comunicação em tempo real no navegador
- **JSON:** Formato de dados estruturado
- **Visualização de dados:** Gráficos e dashboards
- **Simulação:** Criação de dados sintéticos para testes
- **Arquitetura IoT:** Separação entre sensor, broker e dashboard


**💡 Dica:** Para uma experiência completa, deixe o simulador rodando por alguns minutos e observe como a umidade diminui gradualmente, simulando o processo real de cura do concreto!

