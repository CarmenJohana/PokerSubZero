
import pygame

from game.game import Game

from interface import settings

from interface.screens.main_menu import MainMenuScreen
from interface.screens.game_setup import GameSetupScreen
from interface.screens.game_screen import GameScreen
from interface.screens.pass_turn import PassTurnScreen


class PokerSubZeroApp:

    def __init__(self):

        pygame.init()

        self.screen = pygame.display.set_mode(
            (settings.WIDTH, settings.HEIGHT)
        )

        pygame.display.set_caption(
            settings.WINDOW_TITLE
        )

        self.clock = pygame.time.Clock()
        self.running = True

        self.current_screen = MainMenuScreen()

        self.game = None
        self.game_screen = None
        self.pending_player = None

    def run(self):

        while self.running:

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    self.running = False
                    continue

                result = self.current_screen.handle_event(event)

                if result == "QUIT":

                    self.running = False

                elif result == "GAME_SETUP":

                    self.current_screen = GameSetupScreen()

                elif result == "BACK":

                    self.current_screen = MainMenuScreen()

                elif result == "START_GAME":

                    config = self.current_screen.config

                    self.game = Game(config)
                    self.game.start()

                    self.game_screen = GameScreen(self.game)
                    self.current_screen = self.game_screen
                    
                elif result == "NEXT_HAND":

                    self.game.start_next_hand()

                    self.game_screen.prepare_for_new_hand()

                    self.pending_player = self.game.current_player

                    self.current_screen = PassTurnScreen(
                        self.pending_player
                    )
                elif result == "MENU":

                    self.game = None
                    self.game_screen = None
                    self.pending_player = None

                    self.current_screen = MainMenuScreen()

                elif result == "PASS_TURN":

                    self.pending_player = self.game.current_player

                    self.current_screen = PassTurnScreen(
                        self.pending_player
                    )

                elif result == "READY":

                    self.game_screen.reveal_current_card()

                    self.current_screen = self.game_screen
                    self.pending_player = None

            self.current_screen.draw(self.screen)

            pygame.display.flip()

            self.clock.tick(settings.FPS)

        pygame.quit()

