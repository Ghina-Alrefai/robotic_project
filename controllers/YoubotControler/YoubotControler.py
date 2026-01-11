from controller import Robot

class Controller(Robot):

    colors = {"RED":1, "GREEN":2, "BLUE":3, "YELLOW":4, "UNKNOWN":-1}
    replaceColors = [0]*8
    blockscnt = 0
    lastColor = ""

    def __init__(self):
        super().__init__()
        self.timestep = int(self.getBasicTimeStep())

        # ----------------
        # Cameras
        # ----------------
        self.front_camera = self.getDevice("cameraa")       # youBot camera
        self.front_camera.enable(self.timestep)

        self.under_camera = self.getDevice("under_camera")
        self.under_camera.enable(self.timestep)

        # ----------------
        # Wheels (youBot)
        # ----------------
        self.wheels = []
        wheel_names = ["wheel2", "wheel1", "wheel4", "wheel3"]
        for name in wheel_names:
            wheel = self.getDevice(name)
            wheel.setPosition(float("inf"))
            wheel.setVelocity(0.0)
            self.wheels.append(wheel)

        # ----------------
        # Arm motors
        # ----------------
        self.arm = []
        for i in range(1, 6):
            motor = self.getDevice(f"arm{i}")
            motor.setVelocity(1.0)
            self.arm.append(motor)
        
        self.arm[0].setPosition(2.95)   # rotate arm base to front
        self.arm[1].setPosition(1.57)   # arm2

        
        # ----------------
        # Ground sensor
        # ----------------
        self.ground_sensor = self.getDevice("ground_sensor")
        self.ground_sensor.enable(self.timestep)

        # ----------------
        # Line following
        # ----------------
        self.kp = 0.05
        self.goal = 110
        self.base_speed = 5.0
        self.max_speed = 12.0

    # =====================================================
    # Read color from camera
    # =====================================================
    def read_color_from(self, cam, name):
        image = cam.getImage()
        w = cam.getWidth()
        h = cam.getHeight()

        x = w // 2
        y = h // 2

        r = cam.imageGetRed(image, w, x, y)
        g = cam.imageGetGreen(image, w, x, y)
        b = cam.imageGetBlue(image, w, x, y)

        print(f"🎥 {name} RGB = {r} {g} {b}")

        if r > g and r > b:
            return "RED"
        elif g > r and g > b:
            return "GREEN"
        elif b > r and b > g:
            return "BLUE"
        elif r > b and g > b:
            return "YELLOW"
        else:
            return "UNKNOWN"

    def get_line_value_from_camera(self):
        image = self.under_camera.getImage()
        w = self.under_camera.getWidth()
        h = self.under_camera.getHeight()

        x = w // 2
        y = h // 2

        r = self.under_camera.imageGetRed(image, w, x, y)
        g = self.under_camera.imageGetGreen(image, w, x, y)
        b = self.under_camera.imageGetBlue(image, w, x, y)

        gray = (r + g + b) / 3
        return gray


    def get_line_error(self):
        img = self.under_camera.getImage()
        w = self.under_camera.getWidth()
        h = self.under_camera.getHeight()

        left = 0
        right = 0

        for y in range(h):
            for x in range(w//2):
                r = self.under_camera.imageGetRed(img, w, x, y)
                g = self.under_camera.imageGetGreen(img, w, x, y)
                b = self.under_camera.imageGetBlue(img, w, x, y)
                left += (r + g + b) / 3

            for x in range(w//2, w):
                r = self.under_camera.imageGetRed(img, w, x, y)
                g = self.under_camera.imageGetGreen(img, w, x, y)
                b = self.under_camera.imageGetBlue(img, w, x, y)
                right += (r + g + b) / 3

        return left - right

    # =====================================================
    # Line following (P controller) – youBot
    # =====================================================
    def line_following_p(self):
        value = self.get_line_value_from_camera()
        error = 24 - value
        correction = self.kp * error

        if 0 < self.blockscnt < 9:
            left_speed = right_speed = self.base_speed
        elif error<0:
            left_speed  = -8
            right_speed = 0.5
            
        else:
            left_speed  = self.base_speed + correction
            right_speed = self.base_speed - correction

        left_speed  = max(-self.max_speed, min(self.max_speed, left_speed))
        right_speed = max(-self.max_speed, min(self.max_speed, right_speed))

        # Apply to 4 wheels
        # left side: wheel1 & wheel3
        # right side: wheel2 & wheel4
        self.wheels[0].setVelocity(left_speed)
        self.wheels[2].setVelocity(left_speed)
        self.wheels[1].setVelocity(right_speed)
        self.wheels[3].setVelocity(right_speed)

        print("🖤 GS:", value, "ERR:", error)
        


    # =====================================================
    # Save detected ground color
    # =====================================================
    def saveColor(self, ground_color):
        if ground_color != self.lastColor and self.colors[ground_color] != -1 and self.blockscnt!=-1:
            print(f"blockCnt={self.blockscnt} last color:{self.lastColor}")
            self.replaceColors[self.blockscnt] = self.colors[ground_color]
            self.blockscnt += 1

        if self.colors[ground_color] == -1 and self.blockscnt > 6:
            self.blockscnt = -1

        self.lastColor = ground_color
        print(f"colorArray: {self.replaceColors}")

    # =====================================================
    # Main loop
    # =====================================================
    def run(self):
        while self.step(self.timestep) != -1:

            self.line_following_p()

            ground_color = self.read_color_from(self.under_camera, "UNDER_CAM")
            self.saveColor(ground_color)

            cube_color = self.read_color_from(self.front_camera, "FRONT_CAM")

            print("📍 Ground color:", ground_color)
            print("-" * 40)


controller = Controller()
controller.run()
