"""Defensive units. Stats per type come from the statement (section 5)."""


class Soldier:
    def __init__(self, cost, damage, frequency, range, coordinates):
        self._cost = cost                # money needed to buy it
        self._damage = damage            # damage per attack
        self._frequency = frequency      # attacks per second
        self._range = range              # base range (Rbase)
        self._coordinates = coordinates  # [x, y]

    def getCost(self):
        return self._cost

    def setCost(self, cost):
        self._cost = cost

    def getDamage(self):
        return self._damage

    def setDamage(self, damage):
        self._damage = damage

    def getFrequency(self):
        return self._frequency

    def setFrequency(self, frequency):
        self._frequency = frequency

    def getRange(self):
        return self._range

    def setRange(self, range):
        self._range = range

    def getCoordinates(self):
        return self._coordinates

    def setCoordinates(self, coordinates):
        self._coordinates = coordinates






class Artillery(Soldier):
    def __init__(self, coordinates):
        super().__init__(cost=500, damage=100, frequency=0.2, range=15, coordinates=coordinates)
