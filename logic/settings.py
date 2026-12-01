class Settings:
    def __init__(self, dimensions, k, do, theta, hn, alpha, tp):
        self._dimensions = dimensions  # [width, height]
        self._k = k                    # max number of towers
        self._do = do                  # D0, reference time in S(p)
        self._theta = theta
        self._hn = hn
        self._alpha = alpha            # danger weight in w(e) = t(e) + alpha * P(e)
        self._tp = tp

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
