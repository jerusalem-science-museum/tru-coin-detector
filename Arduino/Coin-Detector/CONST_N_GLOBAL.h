#ifndef CONST_N_GLOBAL_H
#define CONST_N_GLOBAL_H

#include <Arduino.h>
#include<Wire.h>
// for JQ8400/9600 operation see https://github.com/sleemanj/JQ8400_Serial/tree/master
#include <SoftwareSerial.h>
SoftwareSerial mySoftwareSerial(8,9);

// Create the mp3 connection itself, notice how we give it the 
//  serial object we want it to use to talk to the JQ8400 module.
// For example you might use mp3(Serial2) instead of a SoftwareSerial
#include <JQ8400_Serial.h>
//JQ8400_Serial mp3(mySoftwareSerial); for arduino mini 328
JQ8400_Serial mp3(Serial1);//for arduino micro 32U4

/*
*  IO map
 *  A4,A5: I2C data, clock - to MLX90393 magnetic sensor  (via level shifter 5-3.3V)
 *  D2 - Measure switch 
 *  D3 - calibration switch 
 *  D(tbd) for active sound
 *  
 *  *==========Arduino Nano pinout======
 *                      __________
 *out to led A10/D10)PWM-|         |-A9/D9(PWM) out to control sound
 *          D16(SPI MOSI-|         |-A8/D8  Switch input 
 *      D14(PWM SPI MISO-|         |-D7  
 *           D15(SPI SCK-|         |-A7/D6(PWM) 
 *                A0/D18-|         |-D5(PWM)
 *                A1/D19-|         |-A6/D4, 
 *                A2/D27-|         |-D3(I2C SCL PWM) - to SENSOR
 *                A3/D21-|         |-D2(I2C SDA) - to SENSOR
 *                    5V-|         |-GND 
 *                 RESET-|         |-GND
 *                   GND-|         |-RX(D0)
 *                   RAW-|         |-TX(D1) 
 *                        ---USB---
 */
//#define SENS_TRIMMER (A0) // not used in WW board
//#define MEAS_SW (2) // not used in WW board
#define CAL_SW (8) // input from calibration pushbutton switch (nead pull up SW/HW)
//#define ledPin (LED_BUILTIN)Not found on the micro board 
#define AudioOutPin (9)// output fot active audio (and led in WW board)
#define LedOutPin (10)// output fot active led 
#define SERIAL_BAUD_RATE (115200)
#define Addr (0x0C) // default MLX90393 address

const int16_t SOUND_VOLUME = 20;// for JQ player
const int16_t SENSOR_READ_TIME = 50;//(ms) time between request to reading
const int16_t SAMPLE_RATE = 500;//(ms) main loop rate
const int16_t MAX_window_size_XYZ [3] = {2000, 2000, 1000};// MAX max distance from calibration for valid coin 
const int16_t MIN_window_size_XYZ [3] = {0, 0, 0};// MIN max distance from calibration for valid coin 

int16_t Sensitivity =  500 ; // sensitivity trimer A2D read (0 - 1023) setting window size 

uint16_t data[7] = {0,0,0,0,0,0,0};// data from sensor 
int16_t calb_XYZ [3] = {-6833,-7302,-17900};// calibrated magnetic value initial value , upddated with press calbration PB
int16_t read_XYZ [3] = {0, 0, 0};// reading magnetic value 
int16_t dist_XYZ [3] = {0, 0, 0};// distance between calibrated and reading magnetic value 
int16_t window_size_XYZ [3] = {1000, 1000, 500};// distance from calibration for valid coin 
bool meas_sw = 1;//measure switch state, assme not preased 
bool cal_sw = 0;//calibration switch state 

//uint8_t Addr  = 0x0C ;// default MLX90393 address
uint8_t Gain_sel = 0x05; // common default value - can be 0-7, 3 bits [4,5,6] in first registor
//[0-3]bits are HALLCONF, default 0x0C, bit 7 Z_series [0] full register default is 0x5C
//uint8_t Gain_sel = 0x05; // common default value - can be 0-7, 3 bits [4,5,6] in firs registor

#endif /* CONSTANTS_H */
