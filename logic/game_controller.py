from logic.persistence import Persistence
from logic.settings import Settings

# Class that manages the game logic (Orquestator)
class GameController:
    def __init__(self, clock, eventManager, resourceManager, graph, towers, convoy, aiOrchestrator):
        self._clock = clock                      # logical simulation clock (logic.clock.Clock)
        self._eventManager = eventManager        # simulation events (logic.event_manager.EventManager)
        self._resourceManager = resourceManager
        self._graph = graph
        self._towers = towers
        self._convoy = convoy
        self._aiOrchestrator = aiOrchestrator    # "Generar con IA" flow (logic.ai_orchestrator.AIOrchestrator)
        self._scenario = None                    # dictionary of the last valid scenario (AI or JSON)
        self._errorMessage = ""                  # why the last scenario or settings failed, "" if they did not
        # Configurable values of the game, starting with the default ones
        self._settings = Settings(dimensions=[1280, 720], k=5, do=60, theta=90, hn=3, alpha=10, tp=30)

    # Getters and setters
    def getClock(self):
        return self._clock

    def setClock(self, clock):
        self._clock = clock

    def getEventManager(self):
        return self._eventManager

    def setEventManager(self, eventManager):
        self._eventManager = eventManager

    def getResourceManager(self):
        return self._resourceManager

    def setResourceManager(self, resourceManager):
        self._resourceManager = resourceManager

    def getGraph(self):
        return self._graph

    def setGraph(self, graph):
        self._graph = graph

    def getTowers(self):
        return self._towers

    def setTowers(self, towers):
        self._towers = towers

    def getConvoy(self):
        return self._convoy

    def setConvoy(self, convoy):
        self._convoy = convoy

    def getAiOrchestrator(self):
        return self._aiOrchestrator

    def setAiOrchestrator(self, aiOrchestrator):
        self._aiOrchestrator = aiOrchestrator

    def getScenario(self):
        return self._scenario

    def setScenario(self, scenario):
        self._scenario = scenario

    def getErrorMessage(self):
        return self._errorMessage

    def setErrorMessage(self, errorMessage):
        self._errorMessage = errorMessage

    def getSettings(self):
        return self._settings

    def setSettings(self, settings):
        self._settings = settings

    # Turn real time into fixed logical ticks and process the due simulation events.
    def _update(self, realDelta):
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

    
    # --------- Commands called by the UI from the "newGame" screen ----------
    # Build a new game whose map is generated with AI.
    # Return True if the scenario is valid (kept in scenario); otherwise False with errorMessage.
    def createWithAI(self):
        self._scenario = None

        if not self._aiOrchestrator.generateScenario():
            self._errorMessage = self._aiOrchestrator.getErrorMessage()
            return False
        
        self._errorMessage = ""
        self._scenario = Persistence.parseScenario(self._aiOrchestrator.getResponse())
        return True   # pending: "Flujo Pantalla Juego" builds the game from scenario

    # Build a new game whose map is loaded from the JSON file the user selected (path).
    # Return True if the scenario is valid (kept in scenario); otherwise False with errorMessage.
    def loadFromJSON(self, path):
        self._scenario = None

        # 2. Validate the imported JSON
        try:
            content = Persistence.readFile(path)
        except (OSError, UnicodeDecodeError):
            self._errorMessage = "No se pudo leer el archivo seleccionado."
            return False
        
        errorMessage = Persistence.validateSchema(content)

        # 3. Verification: invalid JSON goes back to the initial state with the error message
        if errorMessage:
            self._errorMessage = errorMessage
            return False

        # 4. Valid JSON schema
        self._errorMessage = ""
        self._scenario = Persistence.parseScenario(content)
        return True   # pending: "Flujo Pantalla Juego" builds the game from scenario

    # Build a new game whose map is created manually by the player.
    # It starts with the settings screen, so there is no scenario and no error yet.
    def createManually(self):
        self._scenario = None
        self._errorMessage = ""

    # --------- Commands called by the UI from the "settings" screen ----------
    # Current settings as simple data for the UI, keyed by the "params" names of the JSON schema.
    def readSettings(self):
        return {
            "config_towers": self._settings.getK(),
            "config_score_time": self._settings.getDo(),
            "config_angle": self._settings.getTheta(),
            "config_helicopter_uses": self._settings.getHn(),
            "config_evading_damage_time": self._settings.getAlpha(),
            "config_bridges_reconstruction_time": self._settings.getTp(),
        }

    # Save the values the player typed (same keys as readSettings) into Settings.
    # Return True if they are valid; otherwise False with errorMessage and Settings unchanged.
    def saveSettings(self, values):
        errorMessage = Persistence.validateSettings(values)
        if errorMessage:
            self._errorMessage = errorMessage
            return False

        self._errorMessage = ""
        self._settings.setK(values["config_towers"])
        self._settings.setDo(values["config_score_time"])
        self._settings.setTheta(values["config_angle"])
        self._settings.setHn(values["config_helicopter_uses"])
        self._settings.setAlpha(values["config_evading_damage_time"])
        self._settings.setTp(values["config_bridges_reconstruction_time"])
        return True   # pending: "Flujo Pantalla Juego" builds the game with these settings