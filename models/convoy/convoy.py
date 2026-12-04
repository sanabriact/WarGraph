class Convoy:
    def __init__(self, machines, startVertex):
        self._machines = machines            # list of Machine
        self._currentVertex = startVertex    # GM vertex where the convoy is (or last left)
        self._previousVertex = None          # needed for the "no immediate backtrack" rule
        self._currentCorridor = None         # GM edge being traversed, None at a vertex
        self._corridorProgress = 0.0         # 0.0 to 1.0 along the current corridor
        self._route = []                     # last computed route (list of GM vertices)

    def getMachines(self):
        return self._machines

    def setMachines(self, machines):
        self._machines = machines

    def getCurrentVertex(self):
        return self._currentVertex

    def setCurrentVertex(self, currentVertex):
        self._currentVertex = currentVertex

    def getPreviousVertex(self):
        return self._previousVertex

    def setPreviousVertex(self, previousVertex):
        self._previousVertex = previousVertex

    def getCurrentCorridor(self):
        return self._currentCorridor

    def setCurrentCorridor(self, currentCorridor):
        self._currentCorridor = currentCorridor

    def getCorridorProgress(self):
        return self._corridorProgress

    def setCorridorProgress(self, corridorProgress):
        self._corridorProgress = corridorProgress

    def getRoute(self):
        return self._route

    def setRoute(self, route):
        self._route = route
