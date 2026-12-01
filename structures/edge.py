class Edge:
    # Constructor
    def __init__(self, label1, label2, resistance, times = None, length = 0):
        self.labels = (label1, label2)
        self.available = True
        self.resistance = resistance
        self.times = times
        self.danger = 0
        self.length = length
    
    # Getters and setters
    def getLabels(self):
        return self.labels
    
    def setLabels(self, label1, label2):
        self.labels = (label1, label2)
        
    def getResistance(self):
        return self.resistance
    
    def setResistance(self, newValue):
        self.resistance = newValue
    
    def isAvailable(self):
        return self.available
    
    def setAvailable(self, flag):
        self.available = flag

    def getTimes(self):
        return self.times
    
    def setTimes(self, newTimes):
        self.times = newTimes
    
    def getDanger(self):
        return self.danger
    
    def setDanger(self, newDanger):
        self.danger = newDanger
        
    def getLength(self):
        return self.length
    