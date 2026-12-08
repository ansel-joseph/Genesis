
import pygame
import sys

# Initialize Pygame
pygame.init()

# Create the game window
WIDTH = 1000
HEIGHT = 650

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GENESIS")

# Game clock
clock = pygame.time.Clock()

# Main game loop
running = True

while running:

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Background colour
    screen.fill((25, 30, 35))

    # Update the display
    pygame.display.flip()

    # Limit the game to 60 FPS
    clock.tick(60)

# Close Pygame
pygame.quit()
sys.exit()
