import rclpy
from rclpy.node import Node
from turtlesim.srv import TeleportAbsolute, SetPen
from std_srvs.srv import Empty
import math
import time


class Drawer(Node):
    def __init__(self):
        super().__init__('drawer')

        # Service clients
        self.cli_teleport = self.create_client(TeleportAbsolute, 'turtle1/teleport_absolute')
        self.cli_pen = self.create_client(SetPen, 'turtle1/set_pen')
        self.cli_clear = self.create_client(Empty, '/clear')

        # Wait for services
        for name, cli in [("teleport", self.cli_teleport),
                          ("pen", self.cli_pen),
                          ("clear", self.cli_clear)]:
            while not cli.wait_for_service(timeout_sec=1.0):
                self.get_logger().info(f'Waiting for {name} service...')

        # Screen boundaries (turtlesim is 11x11)
        self.min_x, self.max_x = 1.0, 10.0
        self.min_y, self.max_y = 1.0, 10.0
        self.center_x, self.center_y = 5.5, 5.5
        self.max_radius = min(self.center_x - self.min_x, self.center_y - self.min_y) - 0.5  # Safe radius

        input("Press Enter to start drawing complex shapes...")

        # Draw complex shapes one by one with clearing between each
        self.draw_butterfly()
        self.clear_and_wait("Butterfly complete! Press Enter for Pink Flower...")
        
        self.draw_pink_flower()
        self.clear_and_wait("Pink Flower complete! Press Enter for Geometric Mandala...")
        
        self.draw_geometric_mandala()
        self.clear_and_wait("Geometric Mandala complete! Press Enter for Floral Mandala...")
        
        self.draw_floral_mandala()
        self.clear_and_wait("All shapes complete! Final cleanup...")

        self.get_logger().info("🎉 Finished all complex shapes!")

    def teleport_sync(self, x, y, theta=0.0):
        """Teleport turtle synchronously with boundary checking"""
        # Clamp coordinates to screen boundaries
        x = max(self.min_x, min(self.max_x, x))
        y = max(self.min_y, min(self.max_y, y))
        
        req = TeleportAbsolute.Request()
        req.x = float(x)
        req.y = float(y)
        req.theta = float(theta)
        future = self.cli_teleport.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        time.sleep(0.03)

    def set_pen_sync(self, r, g, b, width=4, off=0):
        """Set pen synchronously"""
        req = SetPen.Request()
        req.r = r
        req.g = g
        req.b = b
        req.width = width
        req.off = off
        future = self.cli_pen.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        time.sleep(0.1)

    def clear_sync(self):
        """Clear screen synchronously"""
        req = Empty.Request()
        future = self.cli_clear.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        time.sleep(0.5)

    def clear_and_wait(self, message):
        """Clear screen and wait for user input"""
        self.get_logger().info(message)
        input("Press Enter to continue...")
        self.clear_sync()
        # Reset to center for next shape
        self.teleport_sync(self.center_x, self.center_y)
        self.set_pen_sync(0, 0, 0, 4, 0)

    def draw_butterfly(self):
        """Draw a beautiful butterfly curve"""
        self.get_logger().info("Drawing Butterfly Curve...")
        self.set_pen_sync(255, 100, 50, 3, 0)  # Orange-red
        
        cx, cy = self.center_x, self.center_y
        scale = 0.7  # Safe scale for boundaries
        points = 500
        
        for i in range(points):
            t = i * 0.025 - 6.0
            # Butterfly curve equation
            r = math.exp(math.cos(t)) - 2 * math.cos(4 * t) + math.pow(math.sin(t/12), 5)
            x = cx + r * math.sin(t) * scale
            y = cy + r * math.cos(t) * scale
            self.teleport_sync(x, y)

    def draw_pink_flower(self):
        """Draw a beautiful pink flower"""
        self.get_logger().info("Drawing Pink Flower...")
        self.set_pen_sync(255, 100, 180, 3, 0)  # Pink color
        
        cx, cy = self.center_x, self.center_y
        max_radius = 2.8  # Safe radius
        petals = 8
        
        for i in range(360 * 2):  # Two full rotations
            angle = math.radians(i / 2)
            radius = max_radius * (0.5 + 0.5 * math.sin(petals * angle)) * (0.7 + 0.3 * math.sin(2 * petals * angle))
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            self.teleport_sync(x, y)

    def draw_geometric_mandala(self):
        """Draw a geometric mandala with precise patterns"""
        self.get_logger().info("Drawing Geometric Mandala...")
        
        cx, cy = self.center_x, self.center_y
        max_layers = 5
        base_radius = 1.0
        
        for layer in range(max_layers):
            # Different color for each layer
            colors = [
                (100, 200, 255),  # Light blue
                (255, 100, 100),  # Light red
                (100, 255, 100),  # Light green
                (255, 255, 100),  # Yellow
                (200, 100, 255)   # Purple
            ]
            r, g, b = colors[layer % len(colors)]
            self.set_pen_sync(r, g, b, 2, 0)
            
            radius = base_radius + layer * 0.8
            segments = 6 + layer * 2  # Increasing segments per layer
            
            # Draw outer circle
            points = 80
            for i in range(points + 1):
                angle = 2 * math.pi * i / points
                x = cx + radius * math.cos(angle)
                y = cy + radius * math.sin(angle)
                self.teleport_sync(x, y)
            
            # Draw geometric patterns (triangles/hexagons)
            for segment in range(segments):
                segment_angle = 2 * math.pi * segment / segments
                
                # Draw lines from center to circle
                inner_radius = radius * 0.3
                outer_radius = radius * 0.9
                
                # Line from inner to outer
                x1 = cx + inner_radius * math.cos(segment_angle)
                y1 = cy + inner_radius * math.sin(segment_angle)
                x2 = cx + outer_radius * math.cos(segment_angle)
                y2 = cy + outer_radius * math.sin(segment_angle)
                
                self.teleport_sync(x1, y1)
                self.teleport_sync(x2, y2)
                
                # Connect to next segment to form polygons
                next_angle = 2 * math.pi * (segment + 1) / segments
                x3 = cx + outer_radius * math.cos(next_angle)
                y3 = cy + outer_radius * math.sin(next_angle)
                self.teleport_sync(x3, y3)
                self.teleport_sync(x2, y2)  # Back to center line

    def draw_floral_mandala(self):
        """Draw a floral mandala with petal-like patterns"""
        self.get_logger().info("Drawing Floral Mandala...")
        
        cx, cy = self.center_x, self.center_y
        max_layers = 4
        
        for layer in range(max_layers):
            # Pastel colors for floral mandala
            colors = [
                (255, 150, 200),  # Light pink
                (150, 220, 255),  # Light blue
                (200, 255, 150),  # Light green
                (255, 220, 150)   # Light orange
            ]
            r, g, b = colors[layer % len(colors)]
            self.set_pen_sync(r, g, b, 2, 0)
            
            base_radius = 0.5 + layer * 1.2
            petals = 8 + layer * 3
            
            # Draw each petal in the layer
            for petal in range(petals):
                angle = 2 * math.pi * petal / petals
                
                # Draw a single petal with curved shape
                petal_points = 30
                for p in range(petal_points + 1):
                    # Parametric petal shape
                    t = p / petal_points
                    petal_angle = angle + math.sin(t * math.pi) * 0.8
                    petal_radius = base_radius * (0.3 + 0.7 * math.sin(t * math.pi))
                    
                    x = cx + petal_radius * math.cos(petal_angle)
                    y = cy + petal_radius * math.sin(petal_angle)
                    self.teleport_sync(x, y)
                
                # Return to center before next petal
                self.teleport_sync(cx, cy)
            
            # Draw inner circle to connect petals
            if layer > 0:
                circle_points = 60
                inner_radius = base_radius * 0.4
                for i in range(circle_points + 1):
                    circle_angle = 2 * math.pi * i / circle_points
                    x = cx + inner_radius * math.cos(circle_angle)
                    y = cy + inner_radius * math.sin(circle_angle)
                    self.teleport_sync(x, y)


def main(args=None):
    rclpy.init(args=args)
    node = Drawer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()