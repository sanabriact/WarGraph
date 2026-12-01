class ResourceManager:
    def __init__(self, availableMoney, costs):
        self._availableMoney = availableMoney
        self._costs = costs            # dict: resource name -> cost

    def getAvailableMoney(self):
        return self._availableMoney

    def setAvailableMoney(self, availableMoney):
        self._availableMoney = availableMoney

    def getCosts(self):
        return self._costs

    def setCosts(self, costs):
        self._costs = costs