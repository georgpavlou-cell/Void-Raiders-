import tkinter as tk
import random
import time
import math

class SpaceShooter:
    def __init__(self, root):
        self.root = root
        self.root.title("2D Space Rivals")
        
        # Μέγεθος οθόνης
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        
        if self.screen_width < 100: self.screen_width = 380
        if self.screen_height < 100: self.screen_height = 650
        
        self.game_height = self.screen_height - 210
        
        self.score = 0
        self.game_over = False
        
        # Μεταβλητές για το κρατημένο πάτημα των κουμπιών
        self.is_moving_left = False
        self.is_moving_right = False
        self.is_firing = False
        self.last_auto_fire_time = 0
        
        self.last_click_time = 0
        self.click_count = 0
        
        # 1. Η ΟΘΟΝΗ ΤΟΥ ΠΑΙΧΝΙΔΙΟΥ
        self.canvas = tk.Canvas(root, width=self.screen_width, height=self.game_height, bg="#030313", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, side=tk.TOP)
        
        self.score_text = self.canvas.create_text(60, 40, text="Score: 0", fill="white", font=("Arial", 16, "bold"))
        self.weapon_text = self.canvas.create_text(self.screen_width - 80, 40, text="Weapon: Normal", fill="cyan", font=("Arial", 12, "bold"))
        
        self.stars = []
        for _ in range(35):
            sx = random.randint(0, self.screen_width)
            sy = random.randint(0, self.game_height)
            star = self.canvas.create_oval(sx, sy, sx+2, sy+2, fill="white")
            self.stars.append(star)
        
        # === ΤΑ ΜΕΓΑΛΑ ΣΚΑΦΗ ΤΗΣ ΟΜΑΔΑΣ (5 ΣΚΑΦΗ) ===
        player_y = self.game_height - 140
        mid_x = self.screen_width / 2
        
        self.fleet_parts = []
        self.ship_bodies = []
        
        # Αποστάσεις για 5 σκάφη στη σειρά
        offsets = [-100, -50, 0, 50, 100] 
        
        for offset in offsets:
            ship_x = mid_x + offset
            
            engine = self.canvas.create_oval(ship_x-14, player_y+45, ship_x+14, player_y+65, fill="yellow", outline="orange")
            wing_l = self.canvas.create_polygon(ship_x-24, player_y+20, mid_x+offset-45, player_y+50, ship_x-24, player_y+50, fill="red", outline="white")
            wing_r = self.canvas.create_polygon(ship_x+24, player_y+20, mid_x+offset+45, player_y+50, ship_x+24, player_y+50, fill="red", outline="white")
            body = self.canvas.create_polygon(ship_x, player_y, ship_x-24, player_y+45, ship_x+24, player_y+45, fill="#00ffcc", outline="white")
            
            self.fleet_parts.extend([engine, wing_l, wing_r, body])
            self.ship_bodies.append(body)
            
        self.player_speed = 18  
        self.bullets = []
        self.enemies = []  
        
        # 2. ΤΕΡΑΣΤΙΑ ΚΟΥΜΠΙΑ ΚΑΤΩ
        btn_frame = tk.Frame(root)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(0, 25))
        
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)
        btn_frame.grid_columnconfigure(2, weight=1)
        
        btn_left = tk.Button(btn_frame, text="LEFT", font=("Arial", 22, "bold"), bg="#1a1a2e", fg="white", height=4)
        btn_left.grid(row=0, column=0, sticky="nsew")
        btn_left.bind("<ButtonPress-1>", lambda e: self.set_move_left(True))
        btn_left.bind("<ButtonRelease-1>", lambda e: self.set_move_left(False))
        
        btn_fire = tk.Button(btn_frame, text="FIRE", font=("Arial", 22, "bold"), bg="#ff0055", fg="white", height=4)
        btn_fire.grid(row=0, column=1, sticky="nsew")
        btn_fire.bind("<ButtonPress-1>", lambda e: self.set_firing(True))
        btn_fire.bind("<ButtonRelease-1>", lambda e: self.set_firing(False))
        
        btn_right = tk.Button(btn_frame, text="RIGHT", font=("Arial", 22, "bold"), bg="#1a1a2e", fg="white", height=4)
        btn_right.grid(row=0, column=2, sticky="nsew")
        btn_right.bind("<ButtonPress-1>", lambda e: self.set_move_right(True))
        btn_right.bind("<ButtonRelease-1>", lambda e: self.set_move_right(False))
        
        self.spawn_enemies()
        self.game_loop()

    def set_move_left(self, state):
        self.is_moving_left = state

    def set_move_right(self, state):
        self.is_moving_right = state

    def set_firing(self, state):
        self.is_firing = state
        if state:
            self.fire_weapon() 

    def fire_weapon(self):
        if self.game_over:
            return
            
        current_time = time.time()
        
        if current_time - self.last_click_time < 0.4:
            self.click_count += 1
        else:
            self.click_count = 1
            
        self.last_click_time = current_time
        
        if self.click_count >= 4:
            for body in self.ship_bodies:
                pos = self.canvas.coords(body)
                tip_x, tip_y = pos[0], pos[1]
                rocket = self.canvas.create_oval(tip_x-45, tip_y-60, tip_x+45, tip_y, fill="#ffcc00", outline="#ff3300", width=3)
                
                bullet_data = {
                    "main": rocket,
                    "parts": [rocket],
                    "type": "rocket",
                    "x_pos": tip_x,
                    "y_pos": tip_y - 30
                }
                self.bullets.append(bullet_data)
            self.click_count = 0 
            self.canvas.itemconfig(self.weapon_text, text="FLEET ROCKETS!", fill="#ffcc00")
        else:
            for body in self.ship_bodies:
                pos = self.canvas.coords(body)
                tip_x, tip_y = pos[0], pos[1]
                glow = self.canvas.create_oval(tip_x-8, tip_y-8, tip_x+8, tip_y+8, fill="#00ffff", outline="")
                core = self.canvas.create_oval(tip_x-4, tip_y-4, tip_x+4, tip_y+4, fill="#ffffff", outline="")
                
                bullet_data = {
                    "main": core,
                    "parts": [glow, core],
                    "type": "plasma",
                    "x_pos": tip_x,
                    "y_pos": tip_y
                }
                self.bullets.append(bullet_data)
            self.canvas.itemconfig(self.weapon_text, text="Weapon: 5x Plasma", fill="cyan")

    def spawn_enemies(self):
        if not self.game_over:
            for _ in range(1):
                x_pos = random.randint(60, int(self.screen_width) - 80)
                y_pos = -50
                points = []
                num_vertices = 8
                radius = 25
                for i in range(num_vertices):
                    angle = (i * 2 * math.pi) / num_vertices
                    r_offset = random.randint(-6, 6)
                    px = x_pos + (radius + r_offset) * math.cos(angle)
                    py = y_pos + (radius + r_offset) * math.sin(angle)
                    points.extend([px, py])
                
                asteroid_body = self.canvas.create_polygon(points, fill="#55443c", outline="#2b1f1a", width=2)
                c1 = self.canvas.create_oval(x_pos-8, y_pos-8, x_pos-2, y_pos-2, fill="#3a2e27", outline="")
                c2 = self.canvas.create_oval(x_pos+5, y_pos+5, x_pos+12, y_pos+12, fill="#3a2e27", outline="")
                
                enemy_data = {
                    "main": asteroid_body,
                    "parts": [asteroid_body, c1, c2],
                    "x_pos": x_pos,
                    "y_pos": y_pos,
                    "angle": random.uniform(0, 10)
                }
                self.enemies.append(enemy_data)
            
            self.root.after(450, self.spawn_enemies)

    def game_loop(self):
        if self.game_over:
            return

        if self.is_moving_left and self.canvas.coords(self.ship_bodies[0])[0] > 30:
            for part in self.fleet_parts:
                self.canvas.move(part, -self.player_speed, 0)
                
        if self.is_moving_right and self.canvas.coords(self.ship_bodies[-1])[0] < self.screen_width - 30:
            for part in self.fleet_parts:
                self.canvas.move(part, self.player_speed, 0)
                
        if self.is_firing:
            current_time = time.time()
            if current_time - self.last_auto_fire_time > 0.060:  
                self.fire_weapon()
                self.last_auto_fire_time = current_time

        for star in self.stars:
            self.canvas.move(star, 0, 2)
            if self.canvas.coords(star)[1] > self.game_height:
                self.canvas.coords(star, random.randint(0, self.screen_width), 0, random.randint(0, self.screen_width)+2, 2)

        for bullet in self.bullets[:]:
            dy = -9 if bullet["type"] == "rocket" else -18
            bullet["y_pos"] += dy
            for part in bullet["parts"]:
                self.canvas.move(part, 0, dy)
            if bullet["y_pos"] < -60: 
                for part in bullet["parts"]: self.canvas.delete(part)
                self.bullets.remove(bullet)

        for enemy in self.enemies[:]:
            enemy["y_pos"] += 7.26
            enemy["angle"] += 0.12  
            dx = math.sin(enemy["angle"]) * 4.5 
            enemy["x_pos"] += dx
            for part in enemy["parts"]:
                self.canvas.move(part, dx, 7.26)
            
            e_x1, e_x2 = enemy["x_pos"] - 25, enemy["x_pos"] + 25
            e_y1, e_y2 = enemy["y_pos"] - 25, enemy["y_pos"] + 25
            
            if e_y2 > self.game_height - 40:
                self.game_over = True
                self.canvas.create_text(self.screen_width/2, self.game_height/2, text="MISSION FAILED\nEarth Destroyed", fill="#ff3333", font=("Arial", 26, "bold"), justify=tk.CENTER)
                return
                
            enemy_destroyed = False
            for bullet in self.bullets[:]:
                b_x, b_y = bullet["x_pos"], bullet["y_pos"]
                if bullet["type"] == "rocket":
                    if b_x >= e_x1 - 40 and b_x <= e_x2 + 40 and b_y >= e_y1 - 30 and b_y <= e_y2 + 30:
                        enemy_destroyed = True
                        for part in bullet["parts"]: self.canvas.delete(part)
                        self.bullets.remove(bullet)
                        self.score += 20  
                        self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
                else:
                    if b_x >= e_x1 - 8 and b_x <= e_x2 + 8 and b_y >= e_y1 and b_y <= e_y2:
                        enemy_destroyed = True
                        for part in bullet["parts"]: self.canvas.delete(part)
                        self.bullets.remove(bullet)
                        self.score += 10
                        self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
                        break
            
            if enemy_destroyed:
                for part in enemy["parts"]: self.canvas.delete(part)
                if enemy in self.enemies: self.enemies.remove(enemy)

        self.root.after(30, self.game_loop)

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}")
    game = SpaceShooter(root)
    root.mainloop()
