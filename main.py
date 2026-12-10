
import pygame
import sys
import math
import random
import json 

pygame.init()

# WINDOW
WIDTH = 1000
HEIGHT = 650

screen = pygame.display.set_mode((WIDTH, HEIGHT))

# LIGHTING OVERLAY
lighting_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
pygame.display.set_caption("GENESIS")

clock = pygame.time.Clock()

# SIMULATION TIME
game_time = 6 * 60  # Minutes since midnight
game_day = 1

TIME_SPEED = 10  # Simulated minutes per real second

# LOAD PREVIOUS SIMULATION TIME
try:
    with open("genesis_save.json", "r") as save_file:
        save_data = json.load(save_file)

        game_time = save_data["game_time"]
        game_day = save_data["game_day"]

    print("Previous simulation restored!")

except (FileNotFoundError, json.JSONDecodeError, KeyError):
    print("No previous save found. Starting a new world.")


# WORLD SETTINGS
TILE_SIZE = 16
WORLD_WIDTH = 100
WORLD_HEIGHT = 80

# CAMERA
camera_x = (WORLD_WIDTH * TILE_SIZE - WIDTH) / 2
camera_y = (WORLD_HEIGHT * TILE_SIZE - HEIGHT) / 2

CAMERA_SPEED = 450

# TERRAIN COLOURS
GRASS = [
    (88, 145, 75),
    (94, 153, 80),
    (82, 138, 70),
    (101, 158, 85)
]

WATER = (55, 125, 175)
SAND = (190, 174, 115)

# GENERATE WORLD
random.seed(42)

world = []
collision_map = []

for y in range(WORLD_HEIGHT):
    row = []
    collision_row = []

    for x in range(WORLD_WIDTH):

        # Winding river
        river_y = 40 + int(7 * math.sin(x / 10))

        distance = abs(y - river_y)

        if distance <= 2:
            tile = WATER
            blocked = True

        elif distance == 3:
            tile = SAND
            blocked = False

        else:
            tile = random.choice(GRASS)
            blocked = False

        collision_row.append(blocked)

        row.append(tile)

    world.append(row)
    collision_map.append(collision_row)

# GENERATE WORLD OBJECTS
objects = []

for y in range(WORLD_HEIGHT):
    for x in range(WORLD_WIDTH):

        # Only place objects on grass
        if world[y][x] in GRASS and random.random() < 0.025:

            object_type = random.choices(
                ["tree", "bush", "rock"],
                weights=[65, 25, 10]
            )[0]

            objects.append((x, y, object_type))


# MAIN GAME LOOP
running = True

while running:

    dt = clock.tick(60) / 1000
    # LIGHTING SYSTEM
    if 360 <= game_time < 1020:
        light_level = 255

    elif 1020 <= game_time < 1140:
        light_level = 255 - int((game_time - 1020) / 120 * 255)

    elif 1140 <= game_time or game_time < 300:
        light_level = 0

    else:
        light_level = int((game_time - 300) / 60 * 255)

    # ADVANCE SIMULATION TIME
    game_time += TIME_SPEED * dt

    if game_time >= 1440:
        game_time -= 1440
        game_day += 1


    # EVENTS
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    # CAMERA MOVEMENT
    keys = pygame.key.get_pressed()

    if keys[pygame.K_w] or keys[pygame.K_UP]:
        camera_y -= CAMERA_SPEED * dt

    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        camera_y += CAMERA_SPEED * dt

    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        camera_x -= CAMERA_SPEED * dt

    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        camera_x += CAMERA_SPEED * dt

    # CAMERA BOUNDARIES
    max_x = WORLD_WIDTH * TILE_SIZE - WIDTH
    max_y = WORLD_HEIGHT * TILE_SIZE - HEIGHT

    camera_x = max(0, min(camera_x, max_x))
    camera_y = max(0, min(camera_y, max_y))

    # DRAW WORLD
    screen.fill((0, 0, 0))

    start_x = int(camera_x // TILE_SIZE)
    start_y = int(camera_y // TILE_SIZE)

    end_x = min(WORLD_WIDTH, int((camera_x + WIDTH) // TILE_SIZE) + 1)
    end_y = min(WORLD_HEIGHT, int((camera_y + HEIGHT) // TILE_SIZE) + 1)

    for y in range(start_y, end_y):
        for x in range(start_x, end_x):

            colour = world[y][x]
            

            screen_x = x * TILE_SIZE - camera_x
            screen_y = y * TILE_SIZE - camera_y

            pygame.draw.rect(
                screen,
                colour,
                (screen_x, screen_y, TILE_SIZE, TILE_SIZE)
            )

    
    # DRAW WORLD OBJECTS
    for x, y, object_type in objects:

        screen_x = int(x * TILE_SIZE - camera_x)
        screen_y = int(y * TILE_SIZE - camera_y)

        if object_type == "tree":

            # Tree trunk
            pygame.draw.rect(
                screen, (105, 65, 35),
                (screen_x + 6, screen_y + 7, 5, 10)
            )

            # Tree leaves
            pygame.draw.rect(
                screen, (35, 105, 45),
                (screen_x - 3, screen_y - 7, 23, 17)
            )

            pygame.draw.rect(
                screen, (48, 125, 53),
                (screen_x + 1, screen_y - 10, 15, 18)
            )

        elif object_type == "bush":

            pygame.draw.rect(
                screen, (40, 110, 45),
                (screen_x + 2, screen_y + 5, 13, 8)
            )

            pygame.draw.rect(
                screen, (65, 140, 60),
                (screen_x + 5, screen_y + 2, 9, 8)
            )

        elif object_type == "rock":

            pygame.draw.rect(
                screen, (105, 110, 110),
                (screen_x + 3, screen_y + 5, 11, 8)
            )

            pygame.draw.rect(
                screen, (145, 150, 145),
                (screen_x + 5, screen_y + 4, 7, 4)
            )

    # DISPLAY SIMULATION TIME
    hours = int(game_time // 60)
    minutes = int(game_time % 60)

    time_font = pygame.font.SysFont("Arial", 24)

    time_text = time_font.render(
        f"Day {game_day} | {hours:02d}:{minutes:02d}",
        True,
        (255, 255, 255)
    )

    screen.blit(time_text, (20, 20))

    # APPLY LIGHTING
    darkness = int((255 - light_level) * 0.65)
    lighting_overlay.fill((0, 0, 20, darkness))
    screen.blit(lighting_overlay, (0, 0))

    pygame.display.flip()
    

# SAVE SIMULATION TIME
save_data = {
    "game_time": game_time,
    "game_day": game_day
}

with open("genesis_save.json", "w") as save_file:
    json.dump(save_data, save_file, indent=4)

print("GENESIS saved successfully!")

pygame.quit()
sys.exit()

