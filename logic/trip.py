class Trip:
    def __init__(self, tripId, soldiers, transport, towerLabel, currentLabel):
        self._tripId = tripId
        self._soldiers = soldiers
        self._transport = transport
        self._towerLabel = towerLabel
        self._currentLabel = currentLabel
        self._currentEdge = None
        self._nextLabel = None
        self._edgeStartTime = 0.0
        self._edgeDuration = 0.0
        self._state = "moving"

    def getTripId(self):
        return self._tripId

    def setTripId(self, tripId):
        self._tripId = tripId

    def getSoldiers(self):
        return self._soldiers

    def setSoldiers(self, soldiers):
        self._soldiers = soldiers

    def getTransport(self):
        return self._transport

    def setTransport(self, transport):
        self._transport = transport

    def getTowerLabel(self):
        return self._towerLabel

    def setTowerLabel(self, towerLabel):
        self._towerLabel = towerLabel

    def getCurrentLabel(self):
        return self._currentLabel

    def setCurrentLabel(self, currentLabel):
        self._currentLabel = currentLabel

    def getCurrentEdge(self):
        return self._currentEdge

    def setCurrentEdge(self, currentEdge):
        self._currentEdge = currentEdge

    def getNextLabel(self):
        return self._nextLabel

    def setNextLabel(self, nextLabel):
        self._nextLabel = nextLabel

    def getEdgeStartTime(self):
        return self._edgeStartTime

    def setEdgeStartTime(self, edgeStartTime):
        self._edgeStartTime = edgeStartTime

    def getEdgeDuration(self):
        return self._edgeDuration

    def setEdgeDuration(self, edgeDuration):
        self._edgeDuration = edgeDuration

    def getState(self):
        return self._state

    def setState(self, state):
        self._state = state
