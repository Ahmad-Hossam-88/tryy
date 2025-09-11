#! /usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Temperature, RelativeHumidity, FluidPressure


class MonitorNode(Node):
    def __init__(self):
        super().__init__("monitor_node")
        self.get_logger().info(
            "Monitor Node started! Waiting for first full set of readings..."
        )

        self.temp_sub = self.create_subscription(
            Temperature, "temperature", self.tcall, 10
        )
        self.hum_sub = self.create_subscription(
            RelativeHumidity, "humidity", self.hcall, 10
        )
        self.pres_sub = self.create_subscription(
            FluidPressure, "pressure", self.pcall, 10
        )

        self.file = open("weather_readings.txt", "w")

        self.llasttemp = None
        self.lasthum = None
        self.lastpres = None

    def tcall(self, msg: Temperature):
        self.llasttemp = msg.temperature
        self.printtt()

    def hcall(self, msg: RelativeHumidity):
        self.lasthum = msg.relative_humidity
        self.printtt()

    def pcall(self, msg: FluidPressure):
        self.lastpres = msg.fluid_pressure
        self.printtt()

    def printtt(self):
        if (
            self.llasttemp is not None
            and self.lasthum is not None
            and self.lastpres is not None
        ):

            log_msg = (
                f"Temp: {self.llasttemp:.2f}°C, "
                f"Humidity: {self.lasthum:.2f}%, "
                f"Pressure: {self.lastpres:.2f} hPa"
            )

            self.get_logger().info(log_msg)
            self.file.write(log_msg + "\n")
            self.file.flush()
            self.llasttemp = None
            self.lasthum = None
            self.lastpres = None


def main():
    rclpy.init()
    node = MonitorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.file.close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
