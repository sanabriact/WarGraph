"""Entry point: builds the objects and starts the game."""

from logic.clock import Clock
from logic.event_manager import EventManager
from ui.game import Game


def main():
    # one simulation tick = 0.1 logical seconds
    clock = Clock(fixedStep=0.1)
    eventManager = EventManager()
    game = Game(dimensions=[1280, 720], fps=60,
                clock=clock, eventManager=eventManager)
    game.run()


if __name__ == "__main__":
    main()
