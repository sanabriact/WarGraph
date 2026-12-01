import heapq
from vertex import Vertex

class Graph:
    #Constructor
    def __init__(self, id, weighted = True, directed = False):
        self.id = id
        self.vertexes = {}
        self.weighted = weighted
        self.directed = directed
    
    def getId(self):
        return self.id
    
    def getVertexes(self):
        return self.vertexes
    
    def setVertex(self, vertex):
        self.vertexes[vertex.getLabel()] = vertex
    
    def isWeighted(self):
        return self.weighted
    
    def isDirected(self):
        return self.directed
    
    #Insert vertex method. (vertex label, vertex value, label list for relationating, weight list related to label list)    
    def insert(self, label, value, adjacencyVertexes = [], weights = []):
        vertex = Vertex(label,value)
        
        if len(self.vertexes) == 0:
            self.vertexes.append(vertex)
        else:
            if (len(adjacencyVertexes) == 0):
                self.vertexes.append(vertex)
            else:
                self._insert(vertex, adjacencyVertexes, weights)

    def _insert(self, vertex, adjacencyVertexes, weights):
        if len(adjacencyVertexes) == 0:
            return
        else:
            adjacencyVertexLabel = adjacencyVertexes.pop(0)
            adjacencyVertex = None
            
            for v in self.vertexes:
                if v.getLabel() == adjacencyVertexLabel:
                    adjacencyVertex = v
            
            if self._isWeighted():
                asocied_weighted = weights.pop(0)
                vertex.setAdjacentVertex(adjacencyVertex, asocied_weighted)
                if not(self._isDirected()):
                    adjacencyVertex.setAdjacentVertex(vertex, asocied_weighted)
            else:
                vertex.setAdjacentVertex(adjacencyVertex)
                if not(self._isDirected()):
                    adjacencyVertex.setAdjacentVertex(vertex)   

            if vertex not in self.vertexes:
                self.vertexes.append(vertex)                
                
            self._insert(vertex, adjacencyVertexes, weights)
    
    # Recursive solution to detect a cycle       
    def hasCycle(self, solutionTree, start, reached, i = 0):
        if start in reached or i == len(solutionTree):
            return start in reached
        else:
            edge = solutionTree[i]

            if edge[0] in reached or edge[1] in reached:
                reached = reached + [edge[0], edge[1]]
                solutionTree = solutionTree[:i] + solutionTree[i + 1:]
                i = 0
            else:
                i += 1

            return self.hasCycle(solutionTree, start, reached, i) 
    
    # ------ GRAPH THEORY ALGORITHMS---- #
    
    # Minimum Spanning Tree      
    def prim(self):
        if len(self.vertexes) == 0:
            return []
        else:
            """ viewedVertexes = set()
            # lessValueAdjacency = ... Pendiente
            queue = []
            solutionTree = []
            solutionTree.append(lessValueAdjacency)
            viewedVertexes.add(lessValueAdjacency[0])
            viewedVertexes.add(lessValueAdjacency[1])
                        
            return self._prim(viewedVertexes, lessValueAdjacency, queue, solutionTree) """
            
    def _prim(self, viewed, lessValueAdjacency, queue, solution):
        next = [lessValueAdjacency[0], lessValueAdjacency[1]]
        order = 0

        while len(viewed) != len(self.vertexes):
            for v in next:
                """ PENDIENTE: for edge in v.getCostListWithObjects():
                    if edge[1] not in viewed:
                        heapq.heappush(queue, (edge[2], order, edge))
                        order += 1 """

            _, _, lessValueAdjacency = heapq.heappop(queue)

            if lessValueAdjacency[1] in viewed:
                next = []

            if not self.hasCycle(solution, lessValueAdjacency[0], [lessValueAdjacency[1]]):
                solution.append(lessValueAdjacency)
                viewed.add(lessValueAdjacency[1])
                next = [lessValueAdjacency[1]]

        return solution
    
    # Minimum cost
    def dijkstra(self, startLabel, endLabel):
            if len(self.vertexes) == 0:
                return []
            else:
                edgesByVertex, marks = self._getEdgesAndMarksByVertex(startLabel)
                result = self._dijkstra(edgesByVertex, startLabel, marks)
    
                start = endLabel
                road = ''
                while start != startLabel:
                    road += start + '<-'
                    start = result[start][0]
                    
                road += startLabel 
                return result, road
            
    def _dijkstra(self, edgesByVertex, startLabel, marks):
        visitedVertexes = set()
        queue = []
        heapq.heappush(queue, (marks[startLabel][1], startLabel))

        while len(queue) > 0:
            actualCost, actualLabel = heapq.heappop(queue)

            # V = (startV, endV, cost)
            for v in edgesByVertex[actualLabel]:
                if v[0] not in visitedVertexes:
                    actualAdjacentVertexValue = marks[v[1]][1]
                    newValue = marks[actualLabel][1] + v[2]

                    if newValue < actualAdjacentVertexValue:
                        marks[v[1]] = (actualLabel, newValue)
                        heapq.heappush(queue, (newValue, v[1]))

            visitedVertexes.add(v[0])

        return marks
                   
