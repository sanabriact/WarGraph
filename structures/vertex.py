class Vertex:
    # Constructor with initial vertex type of normal.
    def __init__(self, id, label, x, y, type = "NORMAL"):
        self.id = id
        self.label = label
        self.coordinates = (x,y)
        self.type = type
        self.edges = []

    # Getters and setters for each atribute
    def getId(self):
        return self.id
    
    def getLabel(self):
        return self.label

    def setLabel(self, label):
        self.label = label

    def getCoordinates(self):
        return self.coordinates
    
    def setCoordinates(self, x, y):
        self.coordinates = (x,y)
    
    def getType(self):
        return self.type
    
    def setType(self, newType):
        self.type = newType
            
    def getEdges(self):
        return self.edges

    def setEdge(self, edge):
        # Check if edge isn't already in the list
        if edge not in self.edges:
            self.edges.append(edge)