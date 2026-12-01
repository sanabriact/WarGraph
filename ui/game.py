import pygame
from ui.render.Button import Button
from ui.render.NumberInput import NumberInput
from ui.file_selector import FileSelector

# Class that generates all visual elements. All of Pygame lives here.
class Game:
    def __init__(self, dimensions, fps, orchestrator):
        pygame.init()
        self._dimensions = dimensions        # [width, height] of the window
        self._fps = fps                                      
        self._screen = pygame.display.set_mode(dimensions, pygame.RESIZABLE | pygame.SCALED)
        self._frameClock = pygame.time.Clock()   # real-time clock, limits the FPS
        self._running = False
        self._currentScreen = "start"        # First window
        self._orchestrator = orchestrator
        self._font = pygame.font.SysFont(None, 36)
        self._titleFont = pygame.font.SysFont(None, 72)
        self._messageFont = pygame.font.SysFont(None, 28)   # error messages under the buttons
        self._buttons = self._createButtons()    # List of buttons depending of the screen
        self._settingsInputs = self._createSettingsInputs()   # Fields of the "settings" screen
        self._fileSelector = FileSelector("Seleccionar escenario JSON", [("JSON", "*.json")]) # File explorer for the "Cargar desde JSON" button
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

    def getMessageFont(self):
        return self._messageFont

    def setMessageFont(self, messageFont):
        self._messageFont = messageFont

    def getButtons(self):
        return self._buttons

    def setButtons(self, buttons):
        self._buttons = buttons

    def getSettingsInputs(self):
        return self._settingsInputs

    def setSettingsInputs(self, settingsInputs):
        self._settingsInputs = settingsInputs

    def getFileSelector(self):
        return self._fileSelector

    def setFileSelector(self, fileSelector):
        self._fileSelector = fileSelector

    def _createButtons(self):
        # Build the buttons of every screen, centered horizontally
        width, height = 320, 60
        x = (self._dimensions[0] - width) // 2
        gap = 20                                          # space between two buttons on the same row
        leftX = (self._dimensions[0] - 2 * width - gap) // 2
        return {
            "start": [
                Button("newGame", "Nueva Partida", (x, 330, width, height)),
            ],
            "newGame": [
                Button("generateWithAI", "Generar con IA", (x, 250, width, height)),
                Button("loadFromJson", "Cargar desde JSON", (x, 330, width, height)),
                Button("createManually", "Crear Manualmente", (x, 410, width, height)),
            ],
            "settings": [
                Button("back", "Volver", (leftX, 560, width, height)),
                Button("save", "Guardar", (leftX + width + gap, 560, width, height)),
            ],
            "game": [],   # pending: "Flujo Pantalla Juego"
        }

    def _createSettingsInputs(self):
        # One field per configurable value. The id is the key used by GameController.readSettings
        width, height = 200, 40
        x = self._dimensions[0] // 2 + 20     # fields on the right half, labels on the left
        return [
            NumberInput("config_towers", "Máximo de torres (k)", (x, 200, width, height), False),
            NumberInput("config_score_time", "Tiempo de referencia del puntaje (D0)", (x, 250, width, height), True),
            NumberInput("config_angle", "Ángulo (theta)", (x, 300, width, height), True),
            NumberInput("config_helicopter_uses", "Usos del helicóptero (hn)", (x, 350, width, height), False),
            NumberInput("config_evading_damage_time", "Tiempo dispuesto a perder para evitar daños (alpha)", (x, 400, width, height), True),
            NumberInput("config_bridges_reconstruction_time", "Tiempo de reconstrucción de puentes (tp)", (x, 450, width, height), True),
        ]

    def run(self):
        # Main loop: runs until the user closes the window.
        self._running = True
        while self._running:
            realDelta = self._frameClock.tick(
                self._fps) / 1000.0   # Seconds since last frame
            self._handleInput()
            self._orchestrator._update(realDelta)
            self._draw()
        pygame.quit()

    def _handleInput(self):
        # Read pygame user events. 
        for inputEvent in pygame.event.get():
            if inputEvent.type == pygame.QUIT:
                self._running = False
                break
            # The fields of the settings screen read clicks and typed keys
            if self._currentScreen == "settings":
                for numberInput in self._settingsInputs:
                    numberInput.handleInput(inputEvent)
            # Only the buttons of the current screen can be clicked
            for button in self._buttons[self._currentScreen]:
                if button.wasClicked(inputEvent):
                    self._onButtonClicked(button.id)
                    break

    def _onButtonClicked(self, buttonId):
        # Decide what to do with a click depending on the current screen.
        if self._currentScreen == "start":
            if buttonId == "newGame":
                self._currentScreen = "newGame"
                
        elif self._currentScreen == "newGame":
            if buttonId == "generateWithAI":
                self._showScenarioResult(self._orchestrator.createWithAI())
            elif buttonId == "loadFromJson":
                # 1. File selection: the explorer opens and the user picks the JSON file
                path = self._fileSelector.selectFile()
                if path:   # "" when the user closes the explorer without choosing a file
                    self._showScenarioResult(self._orchestrator.loadFromJSON(path))
            elif buttonId == "createManually":
                self._orchestrator.createManually()
                self._openSettings()

        elif self._currentScreen == "settings":
            if buttonId == "save":
                # Valid values: go to "Flujo Pantalla Juego". Invalid: stay here with the error message
                if self._orchestrator.saveSettings(self._readSettingsInputs()):
                    self._currentScreen = "game"   # pending: "Flujo Pantalla Juego" renders the game
            elif buttonId == "back":
                # The typed values are discarded: Settings only changes with "Guardar"
                self._orchestrator.setErrorMessage("")
                self._currentScreen = "newGame"

    # Show the settings screen with the current values of Settings (the default ones the first time).
    def _openSettings(self):
        values = self._orchestrator.readSettings()
        for numberInput in self._settingsInputs:
            numberInput.setText(str(values[numberInput.getId()]))
            numberInput.setActive(False)
        self._currentScreen = "settings"

    # Values typed on the settings screen, keyed by the id of each field.
    def _readSettingsInputs(self):
        values = {}
        for numberInput in self._settingsInputs:
            values[numberInput.getId()] = numberInput.toNumber()
        return values

    # Valid scenario: go to the game screen. Invalid: stay on "newGame",
    # where _draw shows the orchestrator's error message.
    def _showScenarioResult(self, isValid):
        if isValid:
            self._currentScreen = "game"   # pending: "Flujo Pantalla Juego" renders the game

    def _draw(self):
        self._screen.fill((30, 30, 30))

        if self._currentScreen == "start":
            self._drawTitle("WarGraph")
        elif self._currentScreen == "newGame":
            self._drawTitle("Nueva Partida")
            errorMessage = self._orchestrator.getErrorMessage()
            if errorMessage:
                self._drawErrorMessage(errorMessage)
        elif self._currentScreen == "settings":
            self._drawTitle("Configuración")
            for numberInput in self._settingsInputs:
                self._drawNumberInput(numberInput)
            errorMessage = self._orchestrator.getErrorMessage()
            if errorMessage:
                self._drawErrorMessage(errorMessage)

        for button in self._buttons[self._currentScreen]:
            self._drawButton(button)
        
        # pending: MapRenderer draws the map, graph and units on the game screen
        pygame.display.flip()

    def _drawTitle(self, text):
        surface = self._titleFont.render(text, True, (230, 230, 230))
        self._screen.blit(surface, surface.get_rect(center=(self._dimensions[0] // 2, 150)))

    # Draw an error message in red under the buttons.
    def _drawErrorMessage(self, text):
        surface = self._messageFont.render(text, True, (230, 90, 90))
        self._screen.blit(surface, surface.get_rect(center=(self._dimensions[0] // 2, 520)))

    def _drawButton(self, button):
        # Draw a button, lighter while the mouse is over it.
        hovered = button.rect.collidepoint(pygame.mouse.get_pos())
        
        if hovered:
            color = (90, 110, 90)
        else:
            color = (60, 80, 60)
            
        pygame.draw.rect(self._screen, color, button.rect, border_radius=8)
        pygame.draw.rect(self._screen, (200, 200, 200), button.rect, width=2, border_radius=8)
        
        label = self._font.render(button.name, True, (240, 240, 240))
        self._screen.blit(label, label.get_rect(center=button.rect.center))

    def _drawNumberInput(self, numberInput):
        # Draw the label on the left and the field on the right, highlighted while it is selected.
        rect = numberInput.getRect()
        label = self._messageFont.render(numberInput.getLabel(), True, (230, 230, 230))
        self._screen.blit(label, label.get_rect(midright=(rect.left - 20, rect.centery)))

        if numberInput.getActive():
            borderColor = (150, 200, 150)
        else:
            borderColor = (200, 200, 200)

        pygame.draw.rect(self._screen, (45, 45, 45), rect, border_radius=6)
        pygame.draw.rect(self._screen, borderColor, rect, width=2, border_radius=6)

        text = numberInput.getText()
        if numberInput.getActive():
            text += "|"   # cursor
        surface = self._font.render(text, True, (240, 240, 240))
        self._screen.blit(surface, surface.get_rect(midleft=(rect.left + 10, rect.centery)))
