# Class that manages the game logic (Orquestator)

class GameController:
    def __init__(self, clock, eventManager, resourceManager, graph, towers, convoy, AIOrchestrator):
        self._clock = clock                      # logical simulation clock (logic.clock.Clock)
        self._eventManager = eventManager        # simulation events (logic.event_manager.EventManager)
        self._resourceManager = resourceManager  
        self._graph = graph                      
        self._towers = towers                    
        self._convoy = convoy
        self.AIOrchestrator = AIOrchestrator            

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

    # Commands called by the UI from the "newGame" screen

    # Build a new game whose map is generated with AI.
    def createWithAI(self):
        scenarioGenerated = self.AIOrchestrator.generateScenario()
    # Build a new game whose map is loaded from a JSON file.
    def loadFromJSON(self):
        pass   # pending: not implemented yet

    # Build a new game whose map is created manually by the player.
    def createManually(self):
        pass   # pending: not implemented yet