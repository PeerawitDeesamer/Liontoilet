#include <WiFi.h>  
#include <PubSubClient.h>
//https://www.hivemq.com/demos/websocket-client/
/// Search/Toilet/Switch
int button_state = 0 ;
const int buttonPin = 15;  
const char* ssid = "Wokwi-GUEST"; ///  wifi ssid 
const char* password = "";
const char* mqtt_server = "broker.hivemq.com";// mosquitto server url

WiFiClient espClient;
PubSubClient client(espClient);
unsigned long lastMsg = 0;
float temp = 0;
float hum = 0;

void setup_wifi() { 
  delay(10);
  Serial.println();
  Serial.print("Connecting to ");
  Serial.println(ssid);

  WiFi.mode(WIFI_STA); 
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) { 
    delay(500);
    Serial.print(".");
  }

  randomSeed(micros());

  Serial.println("");
  Serial.println("WiFi connected");
  Serial.println("IP address: ");
  Serial.println(WiFi.localIP());
}
void callback(char* topic, byte* payload, unsigned int length) { 
  Serial.print("Message arrived [");
  Serial.print(topic);
  Serial.print("] ");
  for (int i = 0; i < length; i++) { 
    Serial.print((char)payload[i]);
  }}
void reconnect() { 
  while (!client.connected()) {
    Serial.print("Attempting MQTT connection...");
    String clientId = "ESP32Client-PW";
    clientId += String(random(0xffff), HEX);
    if (client.connect(clientId.c_str())) {
      Serial.println("Connected");
      client.publish("/ThinkIOT/Publish", "Welcome");
    } else {
      Serial.print("failed, rc=");
      Serial.print(client.state());
      Serial.println(" try again in 5 seconds");
      delay(5000);
    }}
}
void publish(){
  button_state = digitalRead(buttonPin);
  if(button_state == 1){
    client.publish("Search/Toilet/Switch1","{\"toilet\":\"A1\",\"status\":\"available\"}");
  }else{client.publish("Search/Toilet/Switch1","{\"toilet\":\"A1\",\"status\":\"Not available\"}");}
}
void setup() {
  pinMode(2, INPUT);     
  pinMode(15, INPUT);
  Serial.begin(115200);
  setup_wifi(); 
  client.setServer(mqtt_server, 1883);
  client.setCallback(callback); 
}
void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();

  unsigned long now = millis();
  if (now - lastMsg > 1500) { //perintah publish data
    lastMsg = now;
    publish();

    Serial.print("ButtonState: ");
    Serial.println(button_state);
  }
}
