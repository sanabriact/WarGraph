"""Tower that holds soldiers (aggregation: soldiers exist on their own)."""

from structures.queue import Queue


class Tower:
    def __init__(self, height, range):
        self._height = height                # z
        self._soldiers = []                  # list of Soldier (max 3)
        self._range = range
        self._reservationQueue = Queue()     # soldiers on their way to this tower

    def getHeight(self):
        return self._height

    def setHeight(self, height):
        self._height = height

    def getSoldiers(self):
        return self._soldiers

    def setSoldiers(self, soldiers):
        self._soldiers = soldiers

    def getRange(self):
        return self._range

    def setRange(self, range):
        self._range = range

    def getReservationQueue(self):
        return self._reservationQueue

    def setReservationQueue(self, reservationQueue):
        self._reservationQueue = reservationQueue
