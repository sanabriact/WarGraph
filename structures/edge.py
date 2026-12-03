class Edge:
    def __init__(self, labels, resistance, times, length):
        self._labels = labels            # (label1, label2) of its endpoints; order does not matter (undirected)
        self._available = True           # False while it cannot be crossed (e.g. a destroyed bridge)
        self._resistance = resistance
        self._times = times              # transport -> seconds to cross it, e.g. {"feet": 12, "motorcycle": 5}
        self._danger = 0                 # P(e), updated during the game
        self._length = length

    def getLabels(self):
        return self._labels

    def setLabels(self, labels):
        self._labels = labels

    def getAvailable(self):
        return self._available

    def setAvailable(self, available):
        self._available = available

    def getResistance(self):
        return self._resistance

    def setResistance(self, resistance):
        self._resistance = resistance

    def getTimes(self):
        return self._times

    def setTimes(self, times):
        self._times = times

    def getDanger(self):
        return self._danger

    def setDanger(self, danger):
        self._danger = danger

    def getLength(self):
        return self._length

    def setLength(self, length):
        self._length = length
