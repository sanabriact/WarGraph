# Configurable values of a game. Each attribute matches one "params" key of
# data/scenario_schema.txt (shown next to it), except dimensions, which is not in the JSON.
class Settings:
    def __init__(self, dimensions, k, do, theta, hn, alpha, tp):
        self._dimensions = dimensions  # [width, height] of the map
        self._k = k                    # config_towers: max number of towers
        self._do = do                  # config_score_time: D0, reference time in S(p)
        self._theta = theta            # config_angle: angle in degrees (0 to 360)
        self._hn = hn                  # config_helicopter_uses: times the helicopter can be used
        self._alpha = alpha            # config_evading_damage_time: time the convoy is willing to lose to avoid damage
        self._tp = tp                  # config_bridges_reconstruction_time: time to rebuild a bridge

    def getDimensions(self):
        return self._dimensions

    def setDimensions(self, dimensions):
        self._dimensions = dimensions

    def getK(self):
        return self._k

    def setK(self, k):
        self._k = k

    def getDo(self):
        return self._do

    def setDo(self, do):
        self._do = do

    def getTheta(self):
        return self._theta

    def setTheta(self, theta):
        self._theta = theta

    def getHn(self):
        return self._hn

    def setHn(self, hn):
        self._hn = hn

    def getAlpha(self):
        return self._alpha

    def setAlpha(self, alpha):
        self._alpha = alpha

    def getTp(self):
        return self._tp

    def setTp(self, tp):
        self._tp = tp
