class Vertex:
    def __init__(self, id, label, x, y, type="NORMAL"):
        self._id = id
        self._label = label
        self._coordinates = (x, y)
        self._type = type
        self._edges = []

    def getId(self):
        return self._id

    def getLabel(self):
        return self._label

    def setLabel(self, label):
        self._label = label

    def getCoordinates(self):
        return self._coordinates

    def setCoordinates(self, x, y):
        self._coordinates = (x, y)

    def getType(self):
        return self._type

    def setType(self, type):
        self._type = type

    def getEdges(self):
        return self._edges

    def setEdge(self, edge):
        if edge not in self._edges:
            self._edges.append(edge)
