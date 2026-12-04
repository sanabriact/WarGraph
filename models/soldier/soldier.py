# Defensive units. Stats per type come from the statement (section 5).


class Soldier:
    def __init__(self, kind, cost, damage, frequency, range, coordinates):
        self._kind = kind                # "infantry", "sniper" or "artillery"
        self._cost = cost                # money needed to buy it
        self._damage = damage            # damage per attack
        self._frequency = frequency      # attacks per second
        self._range = range              # base range (Rbase)
        self._coordinates = coordinates  # [x, y]

    def getKind(self):
        return self._kind

    def setKind(self, kind):
        self._kind = kind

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


