from controller import Robot

class Controller(Robot):
    def __init__(self):
        super().__init__()
        self.timestep = int(self.getBasicTimeStep())

        # ----------------
        # Cameras
        # ----------------
        self.front_camera = self.getDevice("cameraa")        # أمامية
        self.front_camera.enable(self.timestep)

        self.under_camera = self.getDevice("under_camera")   # سفلية
        self.under_camera.enable(self.timestep)

        # ----------------
        # Motors
        # ----------------
        self.left_motor = self.getDevice("left wheel motor")
        self.right_motor = self.getDevice("right wheel motor")
        self.left_motor.setPosition(float("inf"))
        self.right_motor.setPosition(float("inf"))

        # ----------------
        # Ground sensor (للخط)
        # ----------------
        self.ground_sensor = self.getDevice("ground_sensor")
        self.ground_sensor.enable(self.timestep)

        # ----------------
        # Line following (P only)
        # ----------------
        self.kp = 0.05
        self.goal = 110   # قيمة الخط الأسود

    # =====================================================
    # قراءة لون من كاميرا
    # =====================================================
    def read_color_from(self, cam, name):
        image = cam.getImage()
        width = cam.getWidth()
        height = cam.getHeight()

        x = width // 2
        y = height // 2

        r = cam.imageGetRed(image, width, x, y)
        g = cam.imageGetGreen(image, width, x, y)
        b = cam.imageGetBlue(image, width, x, y)

        print(f"🎥 {name} RGB = {r} {g} {b}")

        if r > g and r > b:
            return "RED"
        elif b > r and b > g:
            return "BLUE"
        elif g > r and g > b:
            return "GREEN"
        elif r>b and g>b :
            return "yellow"
        else:
            return "UNKNOWN"

    # =====================================================
    # Line Following (P)  
    # =====================================================
    def line_following_p(self):
        value = self.ground_sensor.getValue()
        error = self.goal - value

        correction = self.kp * error
        base_speed = 3

        left_speed  = base_speed + correction
        right_speed = base_speed - correction

        left_speed  = max(0, min(6.28, left_speed))
        right_speed = max(0, min(6.28, right_speed))

        self.left_motor.setVelocity(left_speed)
        self.right_motor.setVelocity(right_speed)

        print("🖤 GS:", value, "ERR:", error)
    
    # =====================================================
    # الحلقة الرئيسية
    # =====================================================
    def run(self):
        while self.step(self.timestep) != -1:

            # 1️⃣ السير على الخط
            self.line_following_p()

            # 2️⃣ قراءة لون الأرض
            ground_color = self.read_color_from(self.under_camera, "UNDER_CAM")

            # 3️⃣ قراءة لون المكعب
            cube_color = self.read_color_from(self.front_camera, "FRONT_CAM")

            # 4️⃣ طباعة النتائج
            print("📍 لون الأرض :", ground_color)
            print("📦 لون المكعب:", cube_color)
            print("-" * 40)


controller = Controller()
controller.run()
