#! /usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Temperature, RelativeHumidity, FluidPressure

class MonitorNode(Node):
    def __init__(self):
        super().__init__('monitor_node')
        self.get_logger().info("Monitor Node started! Waiting for first full set of readings...")

        # Create subscriptions
        self.temp_sub = self.create_subscription(Temperature, 'temperature', self.temp_callback, 10)
        self.hum_sub = self.create_subscription(RelativeHumidity, 'humidity', self.hum_callback, 10)
        self.pres_sub = self.create_subscription(FluidPressure, 'pressure', self.pres_callback, 10)

        # Open the file for writing
        self.file = open("weather_readings.txt", "w")

        # NEW: Create variables to store the latest reading of each type
        self.latest_temp = None
        self.latest_hum = None
        self.latest_pres = None

    def temp_callback(self, msg: Temperature):
        # Store the value and check if we can log
        self.latest_temp = msg.temperature
        self.check_and_process_readings()

    def hum_callback(self, msg: RelativeHumidity):
        # Store the value and check if we can log
        self.latest_hum = msg.relative_humidity
        self.check_and_process_readings()

    def pres_callback(self, msg: FluidPressure):
        # Store the value and check if we can log
        self.latest_pres = msg.fluid_pressure
        self.check_and_process_readings()

    # NEW: A single function to check and process data
    def check_and_process_readings(self):
        # Check if we have received one of each message
        if self.latest_temp is not None and self.latest_hum is not None and self.latest_pres is not None:
            
            # Format the combined log message
            log_msg = (f"Temp: {self.latest_temp:.2f}°C, "
                       f"Humidity: {self.latest_hum:.2f}%, "
                       f"Pressure: {self.latest_pres:.2f} hPa")
            
            self.get_logger().info(log_msg)
            
            # Write the same message to the file with a newline
            self.file.write(log_msg + "\n") 
            self.file.flush()

            # IMPORTANT: Reset the variables to None to wait for the next full set
            self.latest_temp = None
            self.latest_hum = None
            self.latest_pres = None
    
def main():
    rclpy.init()
    node = MonitorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # This ensures the file is closed properly when you stop the node
        node.get_logger().info("Closing weather file.")
        node.file.close() 
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()

