from logic.clock import Clock
from logic.event_manager import EventManager
from logic.game_controller import GameController
from ui.game import Game

# One simulation tick with 0.1 logical seconds
clock = Clock(fixedStep=0.1)
# Manager for events
eventManager = EventManager()
# Initialize dimensions of Pygame
width = 1280
height = 720
dimensions = [width, height]
fps = 60

# Initialize orchestrator
clock = Clock(0.1)
eventManager = EventManager()
resourceManager = None
graph = None
towers = []
convoy = None
orchestrator = GameController(clock, eventManager, resourceManager, graph, towers, convoy)

# Initialize game
game = Game(dimensions, fps, orchestrator)
game.run()