/*
 * 10 NIS coin detector for conspiracy exhibit,  True Exhebtio 2026  
 *arduino micro (32U4) version (SET BOARD to ardwino micro )
 * based on https://microcontrollerslab.com/mlx90393-digital-hall-sensor-module-pinout-interfacing-with-arduino/
 * using MLX90393
 * 
 * 
 */
#include "Routines.h" 
 
void setup()
{
  
// initiale switch inputs 
//pinMode(SENS_TRIMMER, INPUT);
//pinMode(MEAS_SW, INPUT_PULLUP);
pinMode(CAL_SW, INPUT_PULLUP);
//pinMode(ledPin, OUTPUT);
//digitalWrite(ledPin, LOW);
pinMode(AudioOutPin, OUTPUT);
digitalWrite(AudioOutPin, LOW);
pinMode(LedOutPin, OUTPUT);
digitalWrite(LedOutPin, LOW);
Serial.println("OUT OFF,");
//pinMode(outPinSound, OUTPUT);
//digitalWrite(outPinSound, LOW);

//Serial1.begin(9600); 

Set_gain(0x05);// 0x5 

startPlaySound(); // start psound player loop mode 

// Initialise I2C communication as MASTER
Wire.begin();
// Initialise serial communication, set baud rate = 9600
//Serial.begin(SERIAL_BAUD_RATE);
delay(3000);
//Serial.println("Start Serial"); 
// Start I2C Transmission
Wire.beginTransmission(Addr);
// Select Write register command
Wire.write(0x60);
// Set AH = 0x02
Wire.write(0x02);
// Set AL = 0xB4, RES for magnetic measurement = 0
Wire.write(0xB4);
// Select address register, (0x02 << 2)
Wire.write(0x08);
// Stop I2C Transmission
Wire.endTransmission();

//Serial.println("first check I2C");
// Request 1 byte of data
Wire.requestFrom(Addr, 1);
// Read status byte
if(Wire.available() == 1)
{
//Serial.println("I2C OK");  
unsigned int c = Wire.read();
}
delay(300);


}
void loop()
{
/*cal_sw = digitalRead(CAL_SW);
if (cal_sw == 0) {
  Serial.println("CAL SWICH PREASED");
}
digitalWrite(AudioOutPin, LOW);  
delay(500);
Serial.print("OUT OFF, ");
digitalWrite(AudioOutPin, HIGH);  
Serial.print("OUT ON, ");
delay(500);
}
*/  

//  Read_sens_trimmer();
//  Set_Window();
  
cal_sw = digitalRead(CAL_SW);
if (cal_sw == 0) {
  Measure();
  Print_measure();
//  test_serial1(); // for testing 
  for(uint8_t i=0; i< 3; ++i){  
    calb_XYZ [i] = read_XYZ [i];// update calibrated 
    delay(2000);// wait befour automatic measure 
    }
  }

delay(SAMPLE_RATE);// measure every xxms
//  test_serial1(); // for testing 
//meas_sw = digitalRead(MEAS_SW);
//if (meas_sw == 0) {
  Measure();
  for(uint8_t i=0; i< 3; ++i){  
    dist_XYZ[i]= abs(calb_XYZ [i] - read_XYZ [i]);// update calibrated 
    Serial.print(dist_XYZ[i]);
    Serial.print(","); // Separator (comma)
    }
    if (is_coin_valid()){
      Serial.println("   Coin OK");
//      digitalWrite(ledPin, HIGH);
      digitalWrite(AudioOutPin, HIGH);
      digitalWrite(LedOutPin, HIGH);
//      digitalWrite(AudioOutPinSound, HIGH);
      }
    else {
      Serial.println("   Coin NOT GOOD");
//      digitalWrite(ledPin, LOW);
      digitalWrite(AudioOutPin, LOW);
      digitalWrite(LedOutPin, LOW);
//      digitalWrite(AudioOutPinSound, LOW);
//      }  
  }

 
}
