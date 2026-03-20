import serial
import logging
import serial.tools.list_ports


class SerialObject:
    """
    Allow to transmit data to a Serial Device like Arduino.
    Example send $255255000
    """

    def __init__(self, portNo=None, baudRate=9600, digits=1, max_retries=5):
        self.portNo = portNo
        self.baudRate = baudRate
        self.digits = digits
        self.max_retries = max_retries
        self.ser = None

        if self.portNo is None:
            for retry_count in range(1, self.max_retries + 1):
                print(f"Attempt {retry_count} of {self.max_retries} to connect...")
                connected = False
                ports = list(serial.tools.list_ports.comports())
                for p in ports:
                    if "Arduino" in p.description:
                        print(f'{p.description} Connected')
                        try:
                            self.ser = serial.Serial(p.device)
                            self.ser.baudrate = baudRate
                            connected = True
                        except Exception as e:
                            print(f"Error connecting: {e}")
                        break
                if connected:
                    break
                else:
                    print(f"Attempt {retry_count} failed. Retrying...")
            if not connected:
                logging.warning("Arduino Not Found. Max retries reached. Running in demo mode (no Arduino).")
        else:
            for retry_count in range(1, self.max_retries + 1):
                print(f"Attempt {retry_count} of {self.max_retries} to connect...")
                try:
                    self.ser = serial.Serial(self.portNo, self.baudRate)
                    print("Serial Device Connected")
                    break
                except Exception:
                    print(f"Attempt {retry_count} failed. Retrying...")
                    if retry_count >= self.max_retries:
                        logging.warning("Serial Device Not Connected. Max retries reached. Running in demo mode.")

    def sendData(self, data):
        """Send a list of values to Arduino."""
        if self.ser is None:
            # Demo mode: just print instead of sending
            print(f"[Demo Mode] Angle data: {data}")
            return
        try:
            send_str = ""
            for val in data:
                send_str += str(int(val)).zfill(self.digits)
            send_str = "$" + send_str + "\n"
            self.ser.write(send_str.encode())
        except Exception as e:
            logging.error(f"Failed to send data: {e}")
