from math import dist, isfinite

from logic.persistence import Persistence
from logic.settings import Settings
from structures.edge import Edge
from structures.graph import Graph
from structures.vertex import Vertex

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
        self._editMode = "select"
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

    def getEditMode(self):
        return self._editMode

    def setEditMode(self, editMode):
        self._editMode = editMode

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
        
        self._loadScenario(self._aiOrchestrator.getResponse())
        return True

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
        self._loadScenario(content)
        return True

    def _loadScenario(self, content):
        self._errorMessage = ""
        self._scenario = Persistence.parseScenario(content)

        values = {}
        for param in self._scenario["params"]:
            values.update(param)
        self._applySettings(values)

        self._prepareMap()

    # Build a new game whose map is created manually by the player.
    # It starts with the settings screen, so there is no scenario and no error yet.
    def createManually(self):
        self._scenario = None
        self._errorMessage = ""

        return self.readSettings()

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
        self._applySettings(values)
        self._prepareMap()
        return True

    def _applySettings(self, values):
        self._settings.setK(values["config_towers"])
        self._settings.setDo(values["config_score_time"])
        self._settings.setTheta(values["config_angle"])
        self._settings.setHn(values["config_helicopter_uses"])
        self._settings.setAlpha(values["config_evading_damage_time"])
        self._settings.setTp(values["config_bridges_reconstruction_time"])

    def _prepareMap(self):
        self._editMode = "select"
        self._graph = {"MAZE": Graph("MAZE"), "ELEVATED": Graph("ELEVATED")}
        
        if self._scenario is None:
            return

        for layer in self._scenario["graphs"]:
            graph = self._graph[layer["type"]]
            for node in layer["vertexes"]:
                graph.insertVertex(Vertex(node["id"], node["label"], node["coordinates"][:], node["type"]))
                
        for group in self._scenario["edges"]:
            graph = self._graph[group["graph_type"]]
            for link in group["edges_list"]:
                times = {}
                for item in link["times"]:
                    times.update(item)

                graph.insertEdge(Edge((link["node1"], link["node2"]), link["resistance"], times, link["length"]))

    # The UI supplies drawing functions; all graphics objects stay in ui/.
    def renderMap(self, drawTerrain, drawGraph):
        drawTerrain()
        drawGraph(self._graph["MAZE"])
        drawGraph(self._graph["ELEVATED"])

    def canEdit(self, layer):
        return (self._editMode != "finished" and
                (layer == "ELEVATED" or (layer == "MAZE" and self._scenario is None)))

    def selectLayer(self, layer):
        if not self.canEdit(layer):
            return False
        
        self._editMode = layer
        self._errorMessage = ""
        return True

    def addMapVertex(self, coordinates):
        if not self.canEdit(self._editMode):
            return
        
        graph = self._graph[self._editMode]
        nodes = graph.getVertexes()
        usedIds = set()
        for node in nodes.values():
            usedIds.add(node.getId())

        index = len(nodes) + 1
        prefix = "M"
        role = "NORMAL"
        if self._editMode == "ELEVATED":
            prefix = "E"
            if not nodes:
                role = "BASE"

        while index in usedIds or prefix + str(index) in nodes:
            index += 1

        graph.insertVertex(Vertex(index, prefix + str(index), list(coordinates), role))
        self._errorMessage = ""

    def markMazeVertex(self, label, role):
        if self._editMode != "MAZE" or not self.canEdit("MAZE") or role not in ("IN", "OUT"):
            return
        
        nodes = self._graph["MAZE"].getVertexes()
        if label in nodes:
            for node in nodes.values():
                if node.getType() == role:
                    node.setType("NORMAL")
            nodes[label].setType(role)
            self._errorMessage = ""

    def getMapEdge(self, origin, destination):
        if not self.canEdit(self._editMode):
            return None
        nodes = self._graph[self._editMode].getVertexes()
        if origin in nodes:
            for edge in nodes[origin].getEdges():
                if edge.getLabels() in ((origin, destination), (destination, origin)):
                    return edge
        return None

    def saveMapEdge(self, origin, destination, resistance):
        if not self.canEdit(self._editMode):
            return False

        graph = self._graph[self._editMode]
        nodes = graph.getVertexes()
        if origin == destination or origin not in nodes or destination not in nodes:
            self._errorMessage = "Arrastra entre dos nodos distintos de la misma capa."
            return False

        if type(resistance) not in (int, float) or not isfinite(resistance) or resistance <= 0:
            self._errorMessage = "Ingresa una resistencia mayor que cero."
            return False

        # Coordinates are metres; edge weights are simulated seconds (one per clock tick).
        length = dist(nodes[origin].getCoordinates(), nodes[destination].getCoordinates())
        if not isfinite(length) or length <= 0:
            self._errorMessage = "La distancia entre los nodos debe ser positiva y finita."
            return False

        walkingMetresPerSecond = 5 * 1000 / 3600
        walkingTime = length / walkingMetresPerSecond
        times = {"feet": walkingTime, "motorcycle": walkingTime / 3}

        edge = self.getMapEdge(origin, destination)
        if edge is None:
            graph.insertEdge(Edge(labels=(origin, destination), resistance=resistance, times=times, length=length))
        else:
            edge.setResistance(resistance)
            edge.setLength(length)
            edge.setTimes(times)

        self._errorMessage = ""
        return True

    def finishMap(self):
        roles = []
        for node in self._graph["MAZE"].getVertexes().values():
            roles.append(node.getType())

        if roles.count("IN") != 1 or roles.count("OUT") != 1:
            self._errorMessage = "Marca un nodo IN y otro OUT en el laberinto antes de finalizar."
            return False
        self._editMode = "finished"
        self._errorMessage = ""
        return True
