#ifndef Routines_h
#define Routines_h

#include "CONST_N_GLOBAL.h" 
void test_serial1(){
  Serial1.print("A");
}
void startPlaySound(){  
  Serial1.begin(9600); //
//  mySoftwareSerial.begin(9600);
  mp3.reset();
  mp3.setVolume(SOUND_VOLUME);
  mp3.setLoopMode(MP3_LOOP_ALL);
  mp3.play();  
}


void Set_gain(uint8_t Gain){
  if ((Gain >= 0x00)&&(Gain <= 0x07)){
    //Wire.beginTransmission(0x0C);    // Start I2C Transmission
    Wire.beginTransmission(Addr);    // Start I2C Transmission
    Wire.write(0x60);    // Select Write register command
    Wire.write(0x00);    // Set AH = 0x00, BIST disabled
    uint8_t AL = Gain;
    AL << 0x3;
    AL += 0x0C;
    // Set AL = 0x5C, Hall plate spinning rate = DEFAULT, GAIN_SEL = 5
    //Wire.write(0x5C);  // Select address register, (0x00 << 2)
    Wire.write(AL);  // Select address register, (0x00 << 2)
    Wire.write(0x00);  // Stop I2C Transmission
    Wire.endTransmission();


    Wire.requestFrom(0x0C, 1);    // Request 1 byte of data
    if(Wire.available() == 1) { 
      unsigned int c = Wire.read();          // Read status byte
      Serial.print ("sensor statuse after gain setting is:  ");
      Serial.println (c);
      }
  }
}

void Read_sens_trimmer(){
//  Sensitivity = analogRead(SENS_TRIMMER);
//  Serial.println(Sensitivity);
}

void Set_Window(){
//    for(uint8_t i=0; i< 3; ++i){  
//      window_size_XYZ [i] = map(Sensitivity, 0, 1023, MIN_window_size_XYZ[i], MAX_window_size_XYZ[i]);
//      Serial.print(window_size_XYZ [i]);
//      Serial.print(", ");
//  }
//  Serial.println("============");
}


void Measure(){
  // Start I2C Transmission
  Wire.beginTransmission(Addr);
  // Start single meaurement mode, ZYX enabled
  Wire.write(0x3E);
  // Stop I2C Transmission
  Wire.endTransmission();
  // Request 1 byte of data
  Wire.requestFrom(Addr, 1);
  // Read status byte
//  Serial.println("try read I2C");
  if(Wire.available() == 1)
  {
//  Serial.println("OK reading....");  
  unsigned int c = Wire.read();
  }
  delay(SENSOR_READ_TIME);
  // Start I2C Transmission
  Wire.beginTransmission(Addr);
  // Send read measurement command, ZYX enabled
  Wire.write(0x4E);
  // Stop I2C Transmission
  Wire.endTransmission();
  // Request 7 bytes of data
  Wire.requestFrom(Addr, 7);
  // Read 7 bytes of data
  // status, xMag msb, xMag lsb, yMag msb, yMag lsb, zMag msb, zMag lsb
  if(Wire.available() == 7);
  {
    for(uint8_t i=0; i< 7; ++i){  
      data[i] = Wire.read();
    }
  }
  // Convert the data
  for(uint8_t i=0; i< 3; ++i){  
    read_XYZ[i] = data[2*i+1] * 256 + data[2*i+2];
  }
}
void Print_measure(){
  // Output data to serial monitor
  for(uint8_t i=0; i< 3; ++i){  
    Serial.print(read_XYZ[i]);
    Serial.print(","); // Separator (comma)
  }
  Serial.println();
}

bool is_coin_valid (){
  bool valid = true; // asume not valid 
  for(uint8_t i=0; i< 3; ++i){  
    if (abs(dist_XYZ[i] >= window_size_XYZ [i])) {
      valid = false;
    }
  }
  return valid; 
}

#endif
