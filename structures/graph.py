import heapq

from structures.edge import Edge
from structures.vertex import Vertex


class Graph:
    def __init__(self, id, weighted=True, directed=False):
        self._id = id
        self._vertexes = {}
        self._weighted = weighted
        self._directed = directed

    def getId(self):
        return self._id

    def getVertexes(self):
        return self._vertexes

    def setVertex(self, vertex):
        self.insert(vertex)

    def isWeighted(self):
        return self._weighted

    def isDirected(self):
        return self._directed

    # Add a vertex or connect an edge whose endpoint labels are already in the graph.
    def insert(self, item):
        if isinstance(item, Vertex):
            label = item.getLabel()
            if label in self._vertexes and self._vertexes[label] is not item:
                raise ValueError("A vertex with this label already exists")
            self._vertexes[label] = item
            return item

        if isinstance(item, Edge):
            labels = item.getLabels()
            if len(labels) != 2 or labels[0] not in self._vertexes or labels[1] not in self._vertexes:
                raise ValueError("Both edge endpoints must already exist in the graph")
            self._vertexes[labels[0]].setEdge(item)
            if not self._directed and labels[1] != labels[0]:
                self._vertexes[labels[1]].setEdge(item)
            return item

        raise TypeError("insert expects a Vertex or Edge instance")

    # Check whether the available edges contain a cycle.
    def hasCycle(self):
        visited = set()
        if self._directed:
            active = set()
            for label in self._vertexes:
                if label not in visited and self._hasDirectedCycleFrom(label, visited, active):
                    return True
            return False
        for label in self._vertexes:
            if label not in visited and self._hasCycleFrom(label, None, visited):
                return True
        return False

    def _hasDirectedCycleFrom(self, label, visited, active):
        visited.add(label)
        active.add(label)
        for edge in self._vertexes[label].getEdges():
            if edge.isAvailable():
                nextLabel = self._getOtherLabel(edge, label)
                if nextLabel is not None:
                    if nextLabel in active:
                        return True
                    if nextLabel not in visited and self._hasDirectedCycleFrom(nextLabel, visited, active):
                        return True
        active.remove(label)
        return False

    def _hasCycleFrom(self, label, parentEdge, visited):
        visited.add(label)
        for edge in self._vertexes[label].getEdges():
            if edge.isAvailable():
                otherLabel = self._getOtherLabel(edge, label)
                if otherLabel is not None:
                    if otherLabel not in visited:
                        if self._hasCycleFrom(otherLabel, edge, visited):
                            return True
                    elif edge is not parentEdge:
                        return True
        return False

    # Return a minimum spanning tree, or a forest when no start label is given.
    def prim(self, startLabel=None, weightKey="feet"):
        if self._directed:
            raise ValueError("Prim requires an undirected graph")
        if startLabel is not None and startLabel not in self._vertexes:
            raise ValueError("Start label must exist in the graph")

        solution = []
        visited = set()
        order = 0
        startLabels = [startLabel] if startLabel is not None else list(self._vertexes)
        for currentStartLabel in startLabels:
            if currentStartLabel not in visited:
                visited.add(currentStartLabel)
                queue = []
                order = self._pushFrontier(currentStartLabel, visited, queue, order, weightKey)
                while queue:
                    weight, _, edge, nextLabel = heapq.heappop(queue)
                    if nextLabel not in visited:
                        visited.add(nextLabel)
                        solution.append(edge)
                        order = self._pushFrontier(nextLabel, visited, queue, order, weightKey)
        return solution

    # Return distance records and the shortest path as vertex labels.
    def dijkstra(self, startLabel, endLabel, weightKey="length"):
        if startLabel not in self._vertexes or endLabel not in self._vertexes:
            raise ValueError("Start and end labels must exist in the graph")

        distances = {label: (None, float("inf")) for label in self._vertexes}
        distances[startLabel] = (None, 0)
        queue = [(0, 0, startLabel)]
        order = 1
        visited = set()

        while queue:
            currentDistance, _, currentLabel = heapq.heappop(queue)
            if currentLabel not in visited:
                visited.add(currentLabel)
                if currentLabel == endLabel:
                    break

                for edge in self._vertexes[currentLabel].getEdges():
                    if edge.isAvailable():
                        nextLabel = self._getOtherLabel(edge, currentLabel)
                        if nextLabel is not None and nextLabel not in visited:
                            edgeWeight = self._getEdgeWeight(edge, weightKey) if self._weighted else 1
                            if edgeWeight < 0:
                                raise ValueError("Dijkstra requires non-negative edge weights")
                            candidateDistance = currentDistance + edgeWeight
                            if candidateDistance < distances[nextLabel][1]:
                                distances[nextLabel] = (currentLabel, candidateDistance)
                                heapq.heappush(queue, (candidateDistance, order, nextLabel))
                                order += 1

        if distances[endLabel][1] == float("inf"):
            return distances, []

        path = []
        currentLabel = endLabel
        while currentLabel is not None:
            path.append(currentLabel)
            currentLabel = distances[currentLabel][0]
        path.reverse()
        return distances, path

    def _pushFrontier(self, label, visited, queue, order, weightKey):
        for edge in self._vertexes[label].getEdges():
            if edge.isAvailable():
                nextLabel = self._getOtherLabel(edge, label)
                if nextLabel is not None and nextLabel not in visited:
                    weight = self._getEdgeWeight(edge, weightKey) if self._weighted else 1
                    heapq.heappush(queue, (weight, order, edge, nextLabel))
                    order += 1
        return order

    def _getOtherLabel(self, edge, label):
        firstLabel, secondLabel = edge.getLabels()
        if firstLabel == label:
            return secondLabel
        if not self._directed and secondLabel == label:
            return firstLabel
        return None

    def _getEdgeWeight(self, edge, weightKey):
        if weightKey == "length":
            return edge.getLength()
        if weightKey == "resistance":
            return edge.getResistance()
        if weightKey == "danger":
            return edge.getDanger()
        if weightKey in ("feet", "motorcycle"):
            times = edge.getTimes()
            if isinstance(times, dict):
                value = times.get(weightKey)
                if value is not None:
                    return value
            elif isinstance(times, (list, tuple)):
                for time in times:
                    if isinstance(time, dict) and weightKey in time:
                        return time[weightKey]
        raise ValueError("Unknown edge weight: " + str(weightKey))
