import pygame
from functools import partial
from ui.render.button import Button
from ui.render.map_renderer import MapRenderer
from ui.render.number_input import NumberInput
from ui.render.panel_renderer import PanelRenderer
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
        self._settingsInputs = self._createSettingsInputs()   # Fields of the "settings" screen

        mapArea = pygame.Rect(0, 0, dimensions[0] - 360, dimensions[1])
        self._mapRenderer = MapRenderer({}, mapArea.size, mapArea)
        self._panelRenderer = PanelRenderer(self._font, self._messageFont)   # side panel of the "game" screen
        self._dragStart = None
        self._edgeEndpoints = None
        dialog = self._edgeDialogRect()
        self._edgeInputs = [
            NumberInput("resistance", "Resistencia", (dialog.centerx, dialog.y + 75, 150, 40), allowDecimals=True)
        ]
        self._buttons = self._createButtons()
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

    def getMapRenderer(self):
        return self._mapRenderer

    def setMapRenderer(self, mapRenderer):
        self._mapRenderer = mapRenderer

    def getPanelRenderer(self):
        return self._panelRenderer

    def setPanelRenderer(self, panelRenderer):
        self._panelRenderer = panelRenderer

    def getDragStart(self):
        return self._dragStart

    def setDragStart(self, dragStart):
        self._dragStart = dragStart

    def getEdgeEndpoints(self):
        return self._edgeEndpoints

    def setEdgeEndpoints(self, edgeEndpoints):
        self._edgeEndpoints = edgeEndpoints

    def getEdgeInputs(self):
        return self._edgeInputs

    def setEdgeInputs(self, edgeInputs):
        self._edgeInputs = edgeInputs

    def getFileSelector(self):
        return self._fileSelector

    def setFileSelector(self, fileSelector):
        self._fileSelector = fileSelector

    def _edgeDialogRect(self):
        dialog = pygame.Rect(0, 0, 480, 230)
        dialog.center = self._mapRenderer.getMapArea().center
        return dialog

    def _createButtons(self):
        # Build the buttons of every screen, centered horizontally
        width, height = 320, 60
        x = (self._dimensions[0] - width) // 2
        gap = 20                                          # space between two buttons on the same row
        leftX = (self._dimensions[0] - 2 * width - gap) // 2
        panelX = self._dimensions[0] - 340
        dialog = self._edgeDialogRect()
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
            "game": [
                Button("editMaze", "Crear laberinto (Gm)", (panelX, 130, width, height)),
                Button("editElevated", "Editar elevado (Ge)", (panelX, 210, width, height)),
                Button("finishMap", "Finalizar creación", (panelX, 290, width, height)),
            ],
            "edge": [
                Button("back", "Cancelar", (dialog.centerx - 170, dialog.bottom - 62, 160, 44)),
                Button("saveEdge", "Guardar", (dialog.centerx + 10, dialog.bottom - 62, 160, 44)),
            ],
        }

    def _createSettingsInputs(self):
        # One field per configurable value. The id is the key used by GameController.readSettings
        # Two columns: the rules of the scenario on the left, budget and helicopter on the right.
        # Each label is drawn to the left of its field.
        width, height = 160, 40
        leftX = self._dimensions[0] // 2 - 220
        rightX = self._dimensions[0] - 220
        return [
            NumberInput("config_towers", "Máximo de torres (K)", (leftX, 200, width, height), allowDecimals=True),
            NumberInput("config_score_time", "Tiempo de referencia (D0)", (leftX, 250, width, height), True),
            NumberInput("config_angle", "Ángulo (theta)", (leftX, 300, width, height), True),
            NumberInput("config_helicopter_uses", "Usos del helicóptero (hn)", (leftX, 350, width, height), allowDecimals=True),
            NumberInput("config_evading_damage_time", "Penalización por daño (alpha)", (leftX, 400, width, height), True),
            NumberInput("config_bridges_reconstruction_time", "Reconstrucción de puentes (tp)", (leftX, 450, width, height), True),
            NumberInput("config_budget", "Presupuesto inicial", (rightX, 200, width, height), allowDecimals=False),
            NumberInput("config_beta", "Factor de altura (beta)", (rightX, 250, width, height), allowDecimals=True),
            NumberInput("config_helicopter_cost", "Costo por vuelo", (rightX, 300, width, height), allowDecimals=False),
            NumberInput("config_helicopter_speed", "Velocidad helicóptero (m/s)", (rightX, 350, width, height), allowDecimals=True),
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
            elif self._currentScreen == "edge":
                for numberInput in self._edgeInputs:
                    numberInput.handleInput(inputEvent)
            elif self._currentScreen == "game":
                self._handleMapInput(inputEvent)
                if self._currentScreen != "game":
                    continue
            # Only the buttons of the current screen can be clicked
            for button in self._visibleButtons(self._currentScreen):
                if button.wasClicked(inputEvent):
                    self._onButtonClicked(button.id)
                    break

    def _visibleButtons(self, screenName):
        buttons = self._buttons[screenName]
        if screenName != "game":
            return buttons
        if self._orchestrator.getEditMode() == "finished":
            return []

        visible = []
        for button in buttons:
            if button.id != "editMaze" or self._orchestrator.canEdit("MAZE"):
                visible.append(button)
        return visible

    def _handleMapInput(self, event):
        mode = self._orchestrator.getEditMode()
        if mode not in ("MAZE", "ELEVATED"):
            return
        
        renderer = self._mapRenderer
        graph = self._orchestrator.getGraph()[mode]
        scale = renderer.getScale(self._orchestrator.getScenario())

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._dragStart = None
            if renderer.getMapArea().collidepoint(event.pos):
                self._dragStart = (event.pos, renderer.findVertex(graph, event.pos, scale))

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self._dragStart is not None:
            start, origin = self._dragStart
            self._dragStart = None

            if not renderer.getMapArea().collidepoint(event.pos):
                return
            
            destination = renderer.findVertex(graph, event.pos, scale)
            # Maze corridor: created at once with the default velocity. Elevated bridge: dialog for its resistance
            if origin is not None and destination is not None and origin != destination and mode == "MAZE":
                self._orchestrator.saveMapEdge(origin, destination)

            elif origin is not None and destination is not None and origin != destination:
                self._openEdge(origin, destination)

            elif origin is None and destination is None and pygame.Vector2(start).distance_to(event.pos) <= 4:
                coordinates = renderer.toMap(event.pos, scale)
                if coordinates is not None:
                    self._orchestrator.addMapVertex(coordinates)

        elif event.type == pygame.KEYDOWN and mode == "MAZE" and event.key in (pygame.K_i, pygame.K_o):
            label = renderer.findVertex(graph, pygame.mouse.get_pos(), scale)
            role = "IN"

            if event.key == pygame.K_o:
                role = "OUT"
                
            self._orchestrator.markMazeVertex(label, role)

        elif event.type == pygame.WINDOWFOCUSLOST:
            self._dragStart = None

    # Open the dialog of an elevated bridge, which asks for its resistance.
    def _openEdge(self, origin, destination):
        self._edgeEndpoints = (origin, destination)
        existing = self._orchestrator.getMapEdge(origin, destination)
        text = ""
        if existing is not None:
            text = str(existing.getResistance())

        self._edgeInputs[0].setText(text)
        self._edgeInputs[0].setActive(True)
        self._orchestrator.setErrorMessage("")
        self._currentScreen = "edge"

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
                values = self._orchestrator.createManually()
                self._openSettings(values)

        elif self._currentScreen == "settings":
            if buttonId == "save":
                # Valid values: go to "Flujo Pantalla Juego". Invalid: stay here with the error message
                if self._orchestrator.saveSettings(self._readSettingsInputs()):
                    self._currentScreen = "game"
            elif buttonId == "back":
                # The typed values are discarded: Settings only changes with "Guardar"
                self._orchestrator.setErrorMessage("")
                self._currentScreen = "newGame"

        elif self._currentScreen == "game":
            self._dragStart = None
            if buttonId == "finishMap":
                self._orchestrator.finishMap()
            elif buttonId == "editMaze":
                self._orchestrator.selectLayer("MAZE")
            elif buttonId == "editElevated":
                self._orchestrator.selectLayer("ELEVATED")

        elif self._currentScreen == "edge":
            if buttonId == "saveEdge":
                origin, destination = self._edgeEndpoints
                value = self._edgeInputs[0].toNumber()
                if not self._orchestrator.saveMapEdge(origin, destination, value=value):
                    return

            self._edgeEndpoints = None
            self._orchestrator.setErrorMessage("")
            self._currentScreen = "game"

    # Show the settings screen with the current values of Settings (the default ones the first time).
    def _openSettings(self, values):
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
            self._currentScreen = "game"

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

        elif self._currentScreen == "game":
            self._drawMap()
        elif self._currentScreen == "edge":
            self._drawMap()
            for button in self._visibleButtons("game"):
                self._drawButton(button)
            self._drawEdgeDialog()

        for button in self._visibleButtons(self._currentScreen):
            self._drawButton(button)
        
        pygame.display.flip()

    def _drawEdgeDialog(self):
        dialog = self._edgeDialogRect()
        pygame.draw.rect(self._screen, (38, 36, 48), dialog, border_radius=8)
        pygame.draw.rect(self._screen, (222, 190, 125), dialog, width=2, border_radius=8)

        origin, destination = self._edgeEndpoints
        title = self._font.render(f"Puente {origin} – {destination}", True, (248, 237, 208))
        oldClip = self._screen.get_clip()
        self._screen.set_clip(dialog.inflate(-16, -8))
        self._screen.blit(title, title.get_rect(center=(dialog.centerx, dialog.y + 36)))
        self._drawNumberInput(self._edgeInputs[0])

        error = self._orchestrator.getErrorMessage()
        if error:
            message = self._messageFont.render(error, True, (255, 152, 143))
            self._screen.blit(message, message.get_rect(center=(dialog.centerx, dialog.y + 141)))
        self._screen.set_clip(oldClip)

    def _drawMap(self):
        renderer = self._mapRenderer
        area = renderer.getMapArea()
        scale = renderer.getScale(self._orchestrator.getScenario())
        self._screen.set_clip(area)
        self._orchestrator.renderMap(partial(renderer.drawTerrain, self._screen),
                                     partial(renderer.drawGraph, self._screen, scale=scale))
        if self._dragStart is not None and self._dragStart[1] is not None:
            graph = self._orchestrator.getGraph()[self._orchestrator.getEditMode()]
            node = graph.getVertexes()[self._dragStart[1]]
            pygame.draw.line(self._screen, (254, 218, 105), renderer.toScreen(node.getCoordinates(), scale),
                             pygame.mouse.get_pos(), 3)
        self._screen.set_clip(None)

        # Side panel: the editor while the map is built, the tower planning afterwards.
        # The edge dialog shows its own error, so the panel only shows it on the "game" screen.
        panel = pygame.Rect(area.right, 0, self._dimensions[0] - area.right, area.height)
        errorMessage = ""
        if self._currentScreen == "game":
            errorMessage = self._orchestrator.getErrorMessage()

        if self._orchestrator.getPhase() == "edit":
            self._panelRenderer.drawEditor(self._screen, panel, self._orchestrator.getEditMode(), errorMessage)
        else:
            self._panelRenderer.drawPlanning(self._screen, panel, self._orchestrator.getTowerPlanner(), errorMessage)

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
