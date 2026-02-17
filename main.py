"""
Crypts of Shadow - Windows Version
A dark fantasy dungeon crawler with procedural crypts
Cross-platform (Windows, Mac, Linux)
"""

from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random

app = Ursina()

# Similar to shadow-keep but darker theme
GRID_SIZE = 35
TILE_SIZE = 2
PLAYER_SPEED = 8
game_state = type('GameState', (), {'floor': 1, 'hp': 120, 'max_hp': 120, 'kills': 0, 'xp': 0, 'attack_timer': 0})()

def generate_crypt():
    grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    rooms = []
    num_rooms = random.randint(8, 12)

    for _ in range(num_rooms * 4):
        if len(rooms) >= num_rooms: break
        w, h = random.randint(5, 9), random.randint(5, 9)
        x, y = random.randint(2, GRID_SIZE-w-2), random.randint(2, GRID_SIZE-h-2)
        overlap = any(not (x+w+1 < r['x'] or x > r['x']+r['w']+1 or y+h+1 < r['y'] or y > r['y']+r['h']+1) for r in rooms)
        if not overlap:
            for ry in range(y, y+h):
                for rx in range(x, x+w):
                    grid[ry][rx] = 1
            rooms.append({'x': x, 'y': y, 'w': w, 'h': h})

    for i in range(len(rooms)-1):
        r1, r2 = rooms[i], rooms[i+1]
        cx, cy = r1['x']+r1['w']//2, r1['y']+r1['h']//2
        tx, ty = r2['x']+r2['w']//2, r2['y']+r2['h']//2
        while cx != tx:
            grid[cy][cx] = 1
            cx += 1 if cx < tx else -1
        while cy != ty:
            grid[cy][cx] = 1
            cy += 1 if cy < ty else -1
    return grid, rooms

def build_crypt(grid):
    root = Entity()
    for y in range(GRID_SIZE):
        for x in range(GRID_SIZE):
            if grid[y][x] == 1:
                Entity(model='cube', color=color.rgb(25,20,18), position=(x*TILE_SIZE,0,y*TILE_SIZE), scale=(TILE_SIZE,0.1,TILE_SIZE), collider='box', parent=root)
                for dx,dz in [(-1,0),(1,0),(0,-1),(0,1)]:
                    if 0<=x+dx<GRID_SIZE and 0<=y+dz<GRID_SIZE and grid[y+dz][x+dx]==0:
                        Entity(model='cube', color=color.rgb(35,28,25), position=(x*TILE_SIZE+dx*TILE_SIZE/2,2,y*TILE_SIZE+dz*TILE_SIZE/2), scale=(TILE_SIZE if dx==0 else 0.2,4,TILE_SIZE if dz==0 else 0.2), collider='box', parent=root)
    return root

class Enemy(Entity):
    def __init__(self, pos, etype=0):
        hp, dmg, spd, col = [(30,12,2.5,color.rgb(180,180,160)),(40,18,2,color.rgb(80,100,70)),(35,15,3,color.rgb(100,70,120))][etype]
        super().__init__(model='cube', color=col, position=pos, scale=(0.8,1.8,0.8), collider='box')
        self.max_hp, self.hp, self.damage, self.speed, self.attack_timer = hp, hp, dmg, spd, 0
        enemies.append(self)

    def update(self):
        if not hasattr(player, 'position'): return
        dir = player.position - self.position
        dir.y = 0
        if dir.length() > 1.5:
            self.position += dir.normalized() * self.speed * time.dt
        else:
            self.attack_timer -= time.dt
            if self.attack_timer <= 0:
                game_state.hp -= self.damage
                update_ui()
                self.attack_timer = 1

grid, rooms = generate_crypt()
crypt = build_crypt(grid)
enemies = []

start = rooms[0]
player = FirstPersonController(position=Vec3((start['x']+start['w']//2)*TILE_SIZE,1,(start['y']+start['h']//2)*TILE_SIZE), speed=PLAYER_SPEED)
player.cursor.visible = False
player.gravity = 0

for room in rooms[2:]:
    for _ in range(random.randint(2,4)):
        ex, ez = (room['x']+random.randint(1,room['w']-1))*TILE_SIZE, (room['y']+random.randint(1,room['h']-1))*TILE_SIZE
        Enemy(Vec3(ex,1,ez), random.randint(0,2))

hp_text = Text(text=f'HP: {game_state.hp}/{game_state.max_hp}', position=(-0.85,0.45), scale=2, color=color.red)
kills_text = Text(text=f'Kills: {game_state.kills}', position=(-0.85,0.40), scale=2, color=color.yellow)
floor_text = Text(text=f'Crypt Level: {game_state.floor}', position=(-0.85,0.35), scale=2)

def update_ui():
    hp_text.text, kills_text.text = f'HP: {max(0,game_state.hp)}/{game_state.max_hp}', f'Kills: {game_state.kills}'
    if game_state.hp <= 0:
        Text(text=f'DEFEATED\\nCrypt Level: {game_state.floor} | Kills: {game_state.kills}', origin=(0,0), scale=3, color=color.red)
        application.pause()

def update():
    game_state.attack_timer -= time.dt
    if mouse.left and game_state.attack_timer <= 0:
        game_state.attack_timer = 0.35
        for enemy in enemies[:]:
            if distance(enemy.position, player.position) < 2.8:
                forward = Vec3(0,0,1).rotated((0,player.rotation_y,0))
                if forward.dot((enemy.position-player.position).normalized()) > 0.3:
                    enemy.hp -= 20
                    if enemy.hp <= 0:
                        game_state.kills += 1
                        update_ui()
                        enemies.remove(enemy)
                        destroy(enemy)

DirectionalLight(y=2, z=3); AmbientLight(color=color.rgb(15,10,8)); Sky(color=color.rgb(5,5,8))
Text(text='WASD: Move | Mouse: Look | LMB: Attack | Survive the crypts', position=(0,-0.45), origin=(0,0), scale=1.3)
app.run()
