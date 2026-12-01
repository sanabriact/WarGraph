"""Pygame side of the application: opens the window, runs the main loop
and reads user input. Simulation logic is delegated to the EventManager."""

import pygame

from ui.render.Button import Button


class Game:
    def __init__(self, dimensions, fps, clock, eventManager):
        pygame.init()
        self._dimensions = dimensions        # [width, height] of the window
        self._fps = fps                      # max frames per second
        # logical simulation clock (logic.clock.Clock)
        self._clock = clock
        # simulation events (logic.event_manager.EventManager)
        self._eventManager = eventManager
        self._screen = pygame.display.set_mode(dimensions)
        self._frameClock = pygame.time.Clock()   # real-time clock, limits the FPS
        self._running = False
        self._currentScreen = "start"        # "start" or "newGame"
        self._font = pygame.font.SysFont(None, 36)
        self._titleFont = pygame.font.SysFont(None, 72)
        self._buttons = self._createButtons()    # screen name -> list of Button
        pygame.display.set_caption("WarGraph")

    def getDimensions(self):
        return self._dimensions

    def setDimensions(self, dimensions):
        self._dimensions = dimensions

    def getFps(self):
        return self._fps

    def setFps(self, fps):
        self._fps = fps

    def getClock(self):
        return self._clock

    def setClock(self, clock):
        self._clock = clock

    def getEventManager(self):
        return self._eventManager

    def setEventManager(self, eventManager):
        self._eventManager = eventManager

    def getScreen(self):
        return self._screen

    def setScreen(self, screen):
        self._screen = screen

    def getFrameClock(self):
        return self._frameClock

    def setFrameClock(self, frameClock):
        self._frameClock = frameClock

    def getRunning(self):
        return self._running

    def setRunning(self, running):
        self._running = running

    def getCurrentScreen(self):
        return self._currentScreen

    def setCurrentScreen(self, currentScreen):
        self._currentScreen = currentScreen

    def getFont(self):
        return self._font

    def setFont(self, font):
        self._font = font

    def getTitleFont(self):
        return self._titleFont

    def setTitleFont(self, titleFont):
        self._titleFont = titleFont

    def getButtons(self):
        return self._buttons

    def setButtons(self, buttons):
        self._buttons = buttons

    def _createButtons(self):
        """Build the buttons of every screen, centered horizontally."""
        width, height = 320, 60
        x = (self._dimensions[0] - width) // 2
        return {
            "start": [
                Button("newGame", "Nueva Partida", (x, 330, width, height)),
            ],
            "newGame": [
                Button("generateWithAI", "Generar con IA", (x, 250, width, height)),
                Button("loadFromJson", "Cargar desde JSON", (x, 330, width, height)),
                Button("createManually", "Crear Manualmente", (x, 410, width, height)),
            ],
        }

    def run(self):
        """Main loop: runs until the user closes the window."""
        self._running = True
        while self._running:
            realDelta = self._frameClock.tick(
                self._fps) / 1000.0   # seconds since last frame
            self._handleInput()
            self._update(realDelta)
            self._draw()
        pygame.quit()

    def _handleInput(self):
        """Read pygame (user) events. These are not simulation events."""
        for inputEvent in pygame.event.get():
            if inputEvent.type == pygame.QUIT:
                self._running = False
                return
            # only the buttons of the current screen can be clicked
            for button in self._buttons[self._currentScreen]:
                if button.wasClicked(inputEvent):
                    self._onButtonClicked(button.id)
                    break

    def _onButtonClicked(self, buttonId):
        """Decide what to do with a click depending on the current screen."""
        if self._currentScreen == "start":
            if buttonId == "newGame":
                self._currentScreen = "newGame"
        elif self._currentScreen == "newGame":
            if buttonId == "generateWithAI":
                pass   # pending: self._openGenerateWithAIScreen() (does not exist yet)
            elif buttonId == "loadFromJson":
                pass   # pending: self._openLoadFromJsonScreen() (does not exist yet)
            elif buttonId == "createManually":
                pass   # pending: self._openCreateManuallyScreen() (does not exist yet)

    def _update(self, realDelta):
        """Turn real time into fixed logical ticks and process the due simulation events."""
        if self._clock.getStopped():
            return
        accumulator = self._clock.getAccumulator() + realDelta * self._clock.getScale()
        fixedStep = self._clock.getFixedStep()
        while accumulator >= fixedStep:
            accumulator -= fixedStep
            self._clock.setCurrentTime(
                self._clock.getCurrentTime() + fixedStep)
            for event in self._eventManager.popDueEvents(self._clock.getCurrentTime()):
                pass   # pending: dispatch each event type to its handler
        self._clock.setAccumulator(accumulator)

    def _draw(self):
        self._screen.fill((30, 30, 30))
        if self._currentScreen == "start":
            self._drawTitle("WarGraph")
        elif self._currentScreen == "newGame":
            self._drawTitle("Nueva Partida")
        for button in self._buttons[self._currentScreen]:
            self._drawButton(button)
        # pending: MapRenderer draws the map, graph and units on the game screen
        pygame.display.flip()

    def _drawTitle(self, text):
        surface = self._titleFont.render(text, True, (230, 230, 230))
        self._screen.blit(surface, surface.get_rect(center=(self._dimensions[0] // 2, 150)))

    def _drawButton(self, button):
        """Draw a button, lighter while the mouse is over it."""
        hovered = button.rect.collidepoint(pygame.mouse.get_pos())
        color = (90, 110, 90) if hovered else (60, 80, 60)
        pygame.draw.rect(self._screen, color, button.rect, border_radius=8)
        pygame.draw.rect(self._screen, (200, 200, 200), button.rect, width=2, border_radius=8)
        label = self._font.render(button.name, True, (240, 240, 240))
        self._screen.blit(label, label.get_rect(center=button.rect.center))
