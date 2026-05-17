import pygame
import random

# Initialize pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 600
RECT_WIDTH, RECT_HEIGHT = 100, 200
CIRCLE_RADIUS = 5  # Decreased by half
CIRCLE_SPEED = 5
RECT_SPEED = 3

# Colors
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Setup the screen and clock
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Circle Collision Prediction')
clock = pygame.time.Clock()

class Circle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.color = GREEN

    def move(self):
        self.y += CIRCLE_SPEED

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (self.x, self.y), CIRCLE_RADIUS)

    def predict_collision(self, rect_x):
        # Calculate time for the circle to reach the top of the rectangle
        time_reach_top = (HEIGHT - RECT_HEIGHT - self.y) / CIRCLE_SPEED
        # Predict the x-coordinate of the rectangle when the circle reaches its top
        predicted_rect_x_top = (rect_x + time_reach_top * RECT_SPEED) % WIDTH

        # Calculate circle's x-range when it reaches the top of the rectangle
        circle_x_left_top = self.x - CIRCLE_RADIUS
        circle_x_right_top = self.x + CIRCLE_RADIUS

        # Check for collision with the rectangle's top
        if not (circle_x_right_top < predicted_rect_x_top or circle_x_left_top > predicted_rect_x_top + RECT_WIDTH):
            self.color = RED
            return

        # Calculate time for the circle to reach the bottom of the screen
        time_reach_bottom = (HEIGHT - self.y) / CIRCLE_SPEED
        # Predict the x-coordinate of the rectangle when the circle reaches the bottom
        predicted_rect_x_bottom = (rect_x + time_reach_bottom * RECT_SPEED) % WIDTH

        # Calculate circle's x-range when it reaches the bottom
        circle_x_left_bottom = self.x - CIRCLE_RADIUS
        circle_x_right_bottom = self.x + CIRCLE_RADIUS

        # Check for side collision with the rectangle
        if not (circle_x_right_bottom < predicted_rect_x_bottom or circle_x_left_bottom > predicted_rect_x_bottom + RECT_WIDTH):
            self.color = RED


circles = []

# Initial rectangle position
rect_x = WIDTH // 2 - RECT_WIDTH // 2

# Main loop
running = True
while running:
    screen.fill(BLACK)  # Background set to black

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    for _ in range(5):  # Increase the number of circles by 5
        if random.randint(0, 1) < 1:
            circle = Circle(random.randint(0, WIDTH), 0)
            circle.predict_collision(rect_x)
            circles.append(circle)

    pygame.draw.rect(screen, (255, 255, 255), (rect_x, HEIGHT - RECT_HEIGHT, RECT_WIDTH, RECT_HEIGHT))

    for circle in circles[:]:
        circle.move()
        circle.draw(screen)
        if circle.y > HEIGHT:
            circles.remove(circle)

    # Move the rectangle
    rect_x = (rect_x + RECT_SPEED) % WIDTH

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
