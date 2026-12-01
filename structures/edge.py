class Edge:
    def __init__(self, label1, label2, resistance, times=None, length=0):
        self._labels = (label1, label2)
        self._available = True
        self._resistance = resistance
        self._times = times
        self._danger = 0
        self._length = length

    def getLabels(self):
        return self._labels

    def setLabels(self, label1, label2):
        self._labels = (label1, label2)

    def getResistance(self):
        return self._resistance

    def setResistance(self, resistance):
        self._resistance = resistance

    def isAvailable(self):
        return self._available

    def setAvailable(self, available):
        self._available = available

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
