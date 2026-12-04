from logic.trip import Trip


class DeploymentManager:
    def __init__(self, elevatedGraph, towers, resourceManager, eventManager, clock, settings, baseLabel):
        self._elevatedGraph = elevatedGraph
        self._towers = towers
        self._resourceManager = resourceManager
        self._eventManager = eventManager
        self._clock = clock
        self._settings = settings
        self._baseLabel = baseLabel
        self._trips = []
        self._nextTripId = 1
        self._errorMessage = ""

    def getElevatedGraph(self):
        return self._elevatedGraph

    def setElevatedGraph(self, elevatedGraph):
        self._elevatedGraph = elevatedGraph

    def getTowers(self):
        return self._towers

    def setTowers(self, towers):
        self._towers = towers

    def getResourceManager(self):
        return self._resourceManager

    def setResourceManager(self, resourceManager):
        self._resourceManager = resourceManager

    def getEventManager(self):
        return self._eventManager

    def setEventManager(self, eventManager):
        self._eventManager = eventManager

    def getClock(self):
        return self._clock

    def setClock(self, clock):
        self._clock = clock

    def getSettings(self):
        return self._settings

    def setSettings(self, settings):
        self._settings = settings

    def getBaseLabel(self):
        return self._baseLabel

    def setBaseLabel(self, baseLabel):
        self._baseLabel = baseLabel

    def getTrips(self):
        return self._trips

    def setTrips(self, trips):
        self._trips = trips

    def getNextTripId(self):
        return self._nextTripId

    def setNextTripId(self, nextTripId):
        self._nextTripId = nextTripId

    def getErrorMessage(self):
        return self._errorMessage

    def setErrorMessage(self, errorMessage):
        self._errorMessage = errorMessage

    def orderTransport(self, inventoryIndexes, towerLabel, transport):
        if self._resourceManager is None:
            self._errorMessage = "No hay un inventario disponible para ordenar traslados."
            return False

        if not isinstance(inventoryIndexes, list) or not inventoryIndexes:
            self._errorMessage = "Selecciona los soldados que deseas trasladar."
            return False

        if transport not in ("feet", "motorcycle"):
            self._errorMessage = "El transporte debe ser a pie o en motocicleta."
            return False

        if transport == "feet" and len(inventoryIndexes) != 1:
            self._errorMessage = "El traslado a pie requiere exactamente un soldado."
            return False

        if transport == "motorcycle" and (len(inventoryIndexes) < 1 or len(inventoryIndexes) > 2):
            self._errorMessage = "Una motocicleta puede trasladar uno o dos soldados."
            return False

        inventory = self._resourceManager.getInventory()
        selectedIndexes = set()
        selectedSoldiers = []
        for index in inventoryIndexes:
            if type(index) is not int or index < 0 or index >= len(inventory):
                self._errorMessage = "La selección contiene una posición de inventario inválida."
                return False
            if index in selectedIndexes:
                self._errorMessage = "No se puede seleccionar dos veces al mismo soldado."
                return False
            selectedIndexes.add(index)
            selectedSoldiers.append(inventory[index])

        tower = self._findTower(towerLabel)
        if tower is None:
            self._errorMessage = "Selecciona una torre válida en el mapa."
            return False

        if self._freeSlots(tower) < len(selectedSoldiers):
            self._errorMessage = "La torre no tiene cupo suficiente para esos soldados."
            return False

        try:
            distances, route = self._elevatedGraph.dijkstra(
                self._baseLabel,
                towerLabel,
                weightKey=transport,
            )
        except (KeyError, ValueError):
            route = []

        if not route:
            self._errorMessage = "No existe una ruta disponible hasta esa torre."
            return False

        remainingInventory = []
        for index in range(len(inventory)):
            if index not in selectedIndexes:
                remainingInventory.append(inventory[index])

        self._resourceManager.setInventory(remainingInventory)
        reservationQueue = tower.getReservationQueue()
        for soldier in selectedSoldiers:
            reservationQueue.enqueue(soldier)

        trip = Trip(
            tripId=self._nextTripId,
            soldiers=selectedSoldiers,
            transport=transport,
            towerLabel=towerLabel,
            currentLabel=self._baseLabel,
        )
        self._nextTripId += 1
        self._trips.append(trip)
        self._startNextEdge(trip)
        self._errorMessage = ""
        return True

    def handleEvent(self, event):
        eventHandlers = {
            "tripEdgeEnd": self._onEdgeEnd,
            "bridgeRebuilt": self._onBridgeRebuilt,
        }
        handler = eventHandlers.get(event.getEventType())
        if handler is not None:
            handler(event.getData())

    def _startNextEdge(self, trip):
        if trip.getState() == "arrived":
            return

        currentLabel = trip.getCurrentLabel()
        towerLabel = trip.getTowerLabel()
        try:
            distances, route = self._elevatedGraph.dijkstra(
                currentLabel,
                towerLabel,
                weightKey=trip.getTransport(),
            )
        except (KeyError, ValueError):
            route = []

        if not route:
            trip.setCurrentEdge(None)
            trip.setNextLabel(None)
            trip.setState("waiting")
            return

        if len(route) == 1:
            self._arrive(trip)
            return

        nextLabel = route[1]
        currentVertex = self._elevatedGraph.getVertexes()[currentLabel]
        nextEdge = None
        edgeDuration = None
        for edge in currentVertex.getEdges():
            labels = edge.getLabels()
            connectsNextVertex = labels == (currentLabel, nextLabel)
            connectsNextVertex = connectsNextVertex or labels == (nextLabel, currentLabel)
            if edge.getAvailable() and connectsNextVertex:
                candidateDuration = edge.getTimes()[trip.getTransport()]
                if nextEdge is None or candidateDuration < edgeDuration:
                    nextEdge = edge
                    edgeDuration = candidateDuration

        if nextEdge is None:
            trip.setCurrentEdge(None)
            trip.setNextLabel(None)
            trip.setState("waiting")
            return

        edgeStartTime = self._clock.getCurrentTime()
        trip.setCurrentEdge(nextEdge)
        trip.setNextLabel(nextLabel)
        trip.setEdgeStartTime(edgeStartTime)
        trip.setEdgeDuration(edgeDuration)
        trip.setState("moving")
        self._eventManager.schedule(
            time=edgeStartTime + edgeDuration,
            priority=1,
            eventType="tripEdgeEnd",
            data=trip,
        )

    def _onEdgeEnd(self, trip):
        if trip.getState() != "moving" or trip.getCurrentEdge() is None:
            return

        # Edge availability is checked when entering a bridge, so active crossings finish.
        edge = trip.getCurrentEdge()
        nextLabel = trip.getNextLabel()
        if trip.getTransport() == "motorcycle":
            self._wearBridge(edge)

        trip.setCurrentLabel(nextLabel)
        trip.setCurrentEdge(None)
        trip.setNextLabel(None)
        if nextLabel == trip.getTowerLabel():
            self._arrive(trip)
        else:
            self._startNextEdge(trip)

    def _onBridgeRebuilt(self, edge):
        edge.setResistance(edge.getMaxResistance())
        edge.setAvailable(True)

        # Trips are appended in increasing id order, so this retries waiting trips deterministically.
        for trip in self._trips:
            if trip.getState() == "waiting":
                self._startNextEdge(trip)

    def _wearBridge(self, edge):
        resistance = edge.getResistance() - 1
        edge.setResistance(resistance)
        if resistance <= 0 and edge.getAvailable():
            edge.setAvailable(False)
            # A bridge rebuild event runs before trip arrivals at the same logical time.
            rebuildTime = self._clock.getCurrentTime() + self._settings.getTp()
            self._eventManager.schedule(
                time=rebuildTime,
                priority=0,
                eventType="bridgeRebuilt",
                data=edge,
            )

    def _arrive(self, trip):
        tower = self._findTower(trip.getTowerLabel())
        if tower is None:
            return

        arrivingSoldiers = trip.getSoldiers()
        reservationQueue = tower.getReservationQueue()
        remainingReservations = []
        for soldier in reservationQueue.getItems():
            if soldier not in arrivingSoldiers:
                remainingReservations.append(soldier)
        reservationQueue.setItems(remainingReservations)

        towerVertex = self._elevatedGraph.getVertexes()[trip.getTowerLabel()]
        coordinates = towerVertex.getCoordinates()
        for soldier in arrivingSoldiers:
            soldier.setCoordinates(list(coordinates))
            tower.getSoldiers().append(soldier)

        trip.setCurrentLabel(trip.getTowerLabel())
        trip.setCurrentEdge(None)
        trip.setNextLabel(None)
        trip.setState("arrived")

    def _findTower(self, label):
        for tower in self._towers:
            if tower.getVertexLabel() == label:
                return tower
        return None

    def _freeSlots(self, tower):
        return (tower.getCapacity() - len(tower.getSoldiers()) -
                tower.getReservationQueue().size())

    def getTravellers(self, renderTime):
        travellers = []
        vertexes = self._elevatedGraph.getVertexes()
        for trip in self._trips:
            if trip.getState() != "arrived":
                if trip.getCurrentEdge() is None:
                    coordinates = vertexes[trip.getCurrentLabel()].getCoordinates()
                    currentCoordinates = [coordinates[0], coordinates[1]]
                else:
                    startCoordinates = vertexes[trip.getCurrentLabel()].getCoordinates()
                    endCoordinates = vertexes[trip.getNextLabel()].getCoordinates()
                    edgeDuration = trip.getEdgeDuration()
                    if edgeDuration <= 0:
                        progress = 1.0
                    else:
                        progress = (renderTime - trip.getEdgeStartTime()) / edgeDuration
                    if progress < 0:
                        progress = 0.0
                    if progress > 1:
                        progress = 1.0
                    x = startCoordinates[0] + (endCoordinates[0] - startCoordinates[0]) * progress
                    y = startCoordinates[1] + (endCoordinates[1] - startCoordinates[1]) * progress
                    currentCoordinates = [x, y]

                for soldier in trip.getSoldiers():
                    travellers.append({
                        "kind": soldier.getKind(),
                        "transport": trip.getTransport(),
                        "coordinates": currentCoordinates[:],
                    })
        return travellers
