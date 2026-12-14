class GameStateManager:
    def __init__(self):
        self.in_menu = True
        self.menu_page = "main"
        self.paused = False
        self.result = None

    def show_tank_selection(self):
        self.menu_page = "tanks"

    def show_setup(self):
        self.menu_page = "setup"

    def show_main_menu(self):
        self.menu_page = "main"

    def start_game(self):
        self.in_menu = False
        self.menu_page = "main"

    def set_paused(self, paused):
        self.paused = paused

    def finish_game(self, result):
        self.result = result

    def reset_game(self):
        self.paused = False
        self.result = None
