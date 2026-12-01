class Machine:
    def __init__(self, machineId, maxResistance, reward):
        self._machineId = machineId          # unique identity of the machine
        self._maxResistance = maxResistance  # HP at the start
        self._resistance = maxResistance     # current HP
        self._reward = reward                # money given when destroyed
        self._rewardGiven = False            # reward is paid only once

    def getMachineId(self):
        return self._machineId

    def setMachineId(self, machineId):
        self._machineId = machineId

    def getMaxResistance(self):
        return self._maxResistance

    def setMaxResistance(self, maxResistance):
        self._maxResistance = maxResistance

    def getResistance(self):
        return self._resistance

    def setResistance(self, resistance):
        self._resistance = resistance

    def getReward(self):
        return self._reward

    def setReward(self, reward):
        self._reward = reward

    def getRewardGiven(self):
        return self._rewardGiven

    def setRewardGiven(self, rewardGiven):
        self._rewardGiven = rewardGiven





class RobotSoldier(Machine):
    def __init__(self, machineId):
        super().__init__(machineId, maxResistance=50, reward=50)


