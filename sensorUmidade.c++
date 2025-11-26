// =================================================================
// CÓDIGO ESP32 - MONITORAMENTO DE UMIDADE COM MQTT
// =================================================================
#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// --- Configurações de WiFi ---
const char* ssid = "net";        
const char* password = "*****"; 

// --- Configurações do Broker MQTT ---

const char* mqtt_server = "broker.emqx.io";  // EMQX (padrão - mesmo do dashboard)


const int mqtt_port = 1883;
const char* mqtt_topic = "concrete/humidity/sensor001"; // Tópico MQTT para publicar dados
const char* mqtt_client_id = "ESP32_Sensor_001";

// --- Configurações do Sensor ---
const int UMIDADE_PIN = 34; // GPIO 34 é o pino de entrada analógica no ESP32

// --- Variáveis de Calibração do Sensor de Umidade ---
// Estes valores são teóricos e devem ser ajustados conforme seu sensor
const int UMIDADE_MAX_ANALOG = 3000; // Valor lido quando o sensor está MÁXIMO de umidade 
const int UMIDADE_MIN_ANALOG = 1500; // Valor lido quando o sensor está MÍNIMO de umidade 

// --- Intervalo de Envio ---
const unsigned long PUBLISH_INTERVAL = 5000; // Envia dados a cada 5 segundos
unsigned long lastPublishTime = 0;

// --- Objetos WiFi e MQTT ---
WiFiClient espClient;
PubSubClient client(espClient);

// =================================================================
// FUNÇÃO DE CONEXÃO WIFI
// =================================================================
void setup_wifi() {
  delay(10);
  Serial.println();
  Serial.print("Conectando à rede WiFi: ");
  Serial.println(ssid);

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("");
  Serial.println("WiFi conectado!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
}

// =================================================================
// FUNÇÃO DE CALLBACK MQTT 
// =================================================================
void callback(char* topic, byte* payload, unsigned int length) {
  Serial.print("Mensagem recebida no tópico: ");
  Serial.println(topic);
  
  // Processar mensagens recebidas aqui, se necessário
  for (int i = 0; i < length; i++) {
    Serial.print((char)payload[i]);
  }
  Serial.println();
}

// =================================================================
// FUNÇÃO DE RECONEXÃO MQTT
// =================================================================
void reconnect() {
  while (!client.connected()) {
    Serial.print("Tentando conectar ao broker MQTT...");
    
    if (client.connect(mqtt_client_id)) {
      Serial.println("Conectado!");
      // Pode subscrever em tópicos aqui, se necessário
      // client.subscribe("concrete/humidity/commands");
    } else {
      Serial.print("Falha, rc=");
      Serial.print(client.state());
      Serial.println(" Tentando novamente em 5 segundos...");
      delay(5000);
    }
  }
}

// =================================================================
// FUNÇÃO DE LEITURA E ENVIO DE DADOS VIA MQTT
// =================================================================
void sendSensorData() {
  // 1. Leitura do Valor Bruto do Sensor
  // Para simulação, vamos gerar um valor aleatório entre os limites
  // Em produção, use: int analogValue = analogRead(UMIDADE_PIN);
  
  // SIMULAÇÃO: Gera valores que simulam a cura do concreto (umidade decrescente)
  static float simulatedHumidity = 85.0; // Começa com 85%
  static unsigned long lastSimulationTime = 0;
  
  // Simula a queda gradual de umidade (cura do concreto)
  if (millis() - lastSimulationTime > 1000) {
    // Reduz 0.1% a cada segundo (simulação)
    simulatedHumidity -= 0.1;
    if (simulatedHumidity < 30.0) {
      simulatedHumidity = 30.0 + (random(0, 50) / 10.0); // Estabiliza entre 30-35%
    }
    lastSimulationTime = millis();
  }
  
  // Para uso real com sensor, descomente:
  // int analogValue = analogRead(UMIDADE_PIN);
  // float humidityPercentage = map(analogValue, UMIDADE_MIN_ANALOG, UMIDADE_MAX_ANALOG, 0, 100);
  
  float humidityPercentage = simulatedHumidity;
  
  // 2. Limitação do Valor (Garante que o resultado esteja entre 0 e 100%)
  if (humidityPercentage < 0) humidityPercentage = 0;
  if (humidityPercentage > 100) humidityPercentage = 100;

  // 3. Criação do JSON para envio
  StaticJsonDocument<200> doc;
  doc["sensor_id"] = "CONCRETE-001";
  doc["humidity"] = round(humidityPercentage * 10) / 10.0; // Arredonda para 1 casa decimal
  doc["timestamp"] = millis(); // Timestamp em milissegundos desde o início
  doc["analog_value"] = random(UMIDADE_MIN_ANALOG, UMIDADE_MAX_ANALOG); // Simulado
  
  // Converte JSON para string
  char jsonBuffer[200];
  serializeJson(doc, jsonBuffer);

  // 4. Publica os dados no tópico MQTT
  if (client.publish(mqtt_topic, jsonBuffer)) {
    Serial.print("Dados publicados: ");
    Serial.println(jsonBuffer);
  } else {
    Serial.println("Falha ao publicar dados!");
  }

  // 5. Imprimir para debug no Monitor Serial
  Serial.print("Umidade: ");
  Serial.print(humidityPercentage);
  Serial.println(" %");
}

// =================================================================
// FUNÇÃO DE CONFIGURAÇÃO (SETUP)
// =================================================================
void setup() {
  // Inicialização do Monitor Serial para debug
  Serial.begin(115200);
  delay(1000);
  
  // Define o pino de leitura como entrada 
  pinMode(UMIDADE_PIN, INPUT);

  // Calibragem do ADC 
  analogSetAttenuation(ADC_11db); // Define a atenuação para 0-3.6V (tensão de entrada padrão)

  // Conecta ao WiFi
  setup_wifi();

  // Configura o cliente MQTT
  client.setServer(mqtt_server, mqtt_port);
  client.setCallback(callback);

  Serial.println("Inicialização do ESP32 concluída.");
  Serial.println("Aguardando conexão MQTT...");
}

// =================================================================
// FUNÇÃO DE LOOP (LOOP)
// =================================================================
void loop() {
  // Verifica e mantém a conexão MQTT
  if (!client.connected()) {
    reconnect();
  }
  client.loop(); // Processa mensagens MQTT

  // Envia dados no intervalo configurado
  unsigned long now = millis();
  if (now - lastPublishTime >= PUBLISH_INTERVAL) {
    sendSensorData();
    lastPublishTime = now;
  }
}

