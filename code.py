import pygame
 
WIDTH = 1920
HEIGHT = 1080
FPS = 60
BG_COLOR = (0, 70, 30)  # тёмно-зелёный
 
 
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Моя игра")
        self.clock = pygame.time.Clock()
        self.running = True
 
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
 
    def update(self, dt):
        pass  # логика игры
 
    def draw(self):
        self.screen.fill(BG_COLOR)
        # отрисовка объектов
        pygame.display.flip()
 
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000  # время кадра в секундах
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
 
 
if __name__ == "__main__":
    Game().run()

