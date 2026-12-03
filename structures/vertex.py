class Vertex:
    def __init__(self, id, label, coordinates, type):
        self._id = id                    # number >= 0
        self._label = label              # unique name inside its graph (used by the edges)
        self._coordinates = coordinates  # [x, y]
        self._type = type                # "IN", "OUT", "BASE", "TOWER", "CANDIDATE" or "NORMAL"
        self._edges = []                 # edges that touch this vertex (shared with the other endpoint)

    def getId(self):
        return self._id

    def setId(self, id):
        self._id = id

    def getLabel(self):
        return self._label

    def setLabel(self, label):
        self._label = label

    def getCoordinates(self):
        return self._coordinates

    def setCoordinates(self, coordinates):
        self._coordinates = coordinates

    def getType(self):
        return self._type

    def setType(self, type):
        self._type = type

    def getEdges(self):
        return self._edges

    def setEdges(self, edges):
        self._edges = edges
