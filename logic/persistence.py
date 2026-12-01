import json

# Reads scenario JSON files and checks that they follow data/scenario_schema.txt.
# Every method is static: Persistence keeps no state. It is used by the
# "Cargar desde JSON" flow (GameController), the "Generar con IA" flow (AIOrchestrator)
# and the settings screen of "Crear Manualmente" (GameController).
# Error messages are in Spanish because Game shows them on screen.
class Persistence:

    # Read a text file and return its content.
    # Raises OSError / UnicodeDecodeError if it cannot be read; the caller handles them.
    @staticmethod
    def readFile(path):
        with open(path, "r", encoding="utf-8") as file:
            return file.read()

    # Return "" if content is a valid scenario, otherwise the error message.
    # Each validator checks one section; a new rule only needs a new validator in the tuple.
    @staticmethod
    def validateSchema(content):
        try:
            data = json.loads(content)
        except (TypeError, ValueError):   # TypeError if content is None, ValueError if it is not JSON
            return "El contenido no es un JSON válido."
        
        if not isinstance(data, dict):
            return "El JSON debe ser un objeto con \"params\", \"graphs\" y \"edges\"."

        # The order matters: _validateEdges uses the labels of the graphs already validated
        for validator in (Persistence._validateParams, Persistence._validateGraphs, Persistence._validateEdges):
            errorMessage = validator(data)
            if errorMessage:
                return errorMessage
        return ""

    # Return "" if the values typed on the settings screen are valid, otherwise the error message.
    # values: dictionary "params" key -> number, or None when the field is not a number.
    @staticmethod
    def validateSettings(values):
        for value in values.values():
            if not Persistence._isNumber(value):
                return "Todos los campos deben tener un número."
            if value < 0:
                return "Ningún valor puede ser negativo."
            # Pending: add here the other rules of each value (e.g. config_towers > 1, config_angle <= 360)
        return ""

    # Turn a content already validated with validateSchema into a dictionary.
    @staticmethod
    def parseScenario(content):
        return json.loads(content)

    # True for int and float, False for bool (in Python, True is also an int).
    @staticmethod
    def _isNumber(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    # The six configuration parameters, in order, each one alone in its object.
    @staticmethod
    def _validateParams(data):
        # (key, check, rule shown in the error message)
        expectedParams = [
            ("config_towers", lambda value: value > 1, "mayor que 1"),
            ("config_score_time", lambda value: value > 0, "mayor que 0"),
            ("config_angle", lambda value: 0 <= value <= 360, "entre 0 y 360"),
            ("config_helicopter_uses", lambda value: value >= 0, "mayor o igual a 0"),
            ("config_evading_damage_time", lambda value: value >= 0, "mayor o igual a 0"),
            ("config_bridges_reconstruction_time", lambda value: value > 0, "mayor que 0"),
        ]
        
        params = data.get("params")
        if not isinstance(params, list) or len(params) != len(expectedParams):
            return "\"params\" debe ser una lista con los 6 parámetros de configuración."

        for position, (key, check, rule) in enumerate(expectedParams):
            param = params[position]
            if not isinstance(param, dict) or list(param.keys()) != [key]:
                return "El parámetro " + str(position + 1) + " de \"params\" debe ser {\"" + key + "\": número}."
            value = param[key]
            if not Persistence._isNumber(value) or not check(value):
                return "\"" + key + "\" debe ser un número " + rule + "."
        return ""

    # Exactly two graphs, one MAZE and one ELEVATED, each with valid vertexes.
    @staticmethod
    def _validateGraphs(data):
        graphs = data.get("graphs")
        if not isinstance(graphs, list) or len(graphs) != 2:
            return "\"graphs\" debe tener exactamente dos grafos: MAZE y ELEVATED."

        graphTypes = []
        for graph in graphs:
            if isinstance(graph, dict) and isinstance(graph.get("type"), str):
                graphTypes.append(graph["type"])
        if sorted(graphTypes) != ["ELEVATED", "MAZE"]:
            return "\"graphs\" debe tener un grafo de \"type\" MAZE y uno ELEVATED."

        for graph in graphs:
            errorMessage = Persistence._validateVertexes(graph)
            if errorMessage:
                return errorMessage
        return ""

    # Vertexes of one graph: unique id and label, positive coordinates and the type rules.
    @staticmethod
    def _validateVertexes(graph):
        graphType = graph["type"]
        vertexes = graph.get("vertexes")
        if not isinstance(vertexes, list) or not vertexes:
            return graphType + ": \"vertexes\" debe ser una lista con al menos un vértice."

        ids = set()
        labels = set()
        typeCount = {}   # vertex type -> how many vertexes have it
        for vertex in vertexes:
            if not isinstance(vertex, dict):
                return graphType + ": cada vértice debe ser un objeto."

            vertexId = vertex.get("id")
            if not Persistence._isNumber(vertexId) or vertexId < 0:
                return graphType + ": el \"id\" de cada vértice debe ser un número mayor o igual a 0."
            if vertexId in ids:
                return graphType + ": el id " + str(vertexId) + " está repetido."
            ids.add(vertexId)

            label = vertex.get("label")
            if not isinstance(label, str) or not label:
                return graphType + ": el vértice " + str(vertexId) + " debe tener un \"label\" de texto."
            if label in labels:
                return graphType + ": el label \"" + label + "\" está repetido."
            labels.add(label)

            coordinates = vertex.get("coordinates")
            if (not isinstance(coordinates, list) or len(coordinates) != 2
                    or not all(Persistence._isNumber(value) and value > 0 for value in coordinates)):
                return graphType + ": las coordenadas de \"" + label + "\" deben ser dos números mayores que 0."

            vertexType = vertex.get("type")
            if not isinstance(vertexType, str):
                return graphType + ": el \"type\" de \"" + label + "\" debe ser un solo texto, no una lista."
            typeCount[vertexType] = typeCount.get(vertexType, 0) + 1

        # MAZE: one IN, one OUT, the rest NORMAL. ELEVATED: one BASE, the rest NORMAL.
        if graphType == "MAZE":
            allowedTypes = ["IN", "OUT", "NORMAL"]
            uniqueTypes = ["IN", "OUT"]
        else:
            allowedTypes = ["BASE", "NORMAL"]
            uniqueTypes = ["BASE"]

        for vertexType in typeCount:
            if vertexType not in allowedTypes:
                return graphType + ": el tipo de vértice \"" + vertexType + "\" no está permitido."
        for vertexType in uniqueTypes:
            if typeCount.get(vertexType, 0) != 1:
                return graphType + ": debe haber exactamente un vértice de tipo \"" + vertexType + "\"."
        return ""

    # Exactly two edge groups, one per graph_type, each with a flat list of valid edges.
    @staticmethod
    def _validateEdges(data):
        edges = data.get("edges")
        if not isinstance(edges, list) or len(edges) != 2:
            return "\"edges\" debe tener exactamente dos objetos: MAZE y ELEVATED."

        graphTypes = []
        for edgeGroup in edges:
            if isinstance(edgeGroup, dict) and isinstance(edgeGroup.get("graph_type"), str):
                graphTypes.append(edgeGroup["graph_type"])
        if sorted(graphTypes) != ["ELEVATED", "MAZE"]:
            return "\"edges\" debe tener un objeto con \"graph_type\" MAZE y uno ELEVATED."

        # Labels of each graph; node1 and node2 must be one of them
        labelsByGraph = {}
        for graph in data["graphs"]:
            labelsByGraph[graph["type"]] = [vertex["label"] for vertex in graph["vertexes"]]

        for edgeGroup in edges:
            graphType = edgeGroup["graph_type"]
            edgesList = edgeGroup.get("edges_list")
            if not isinstance(edgesList, list):
                return graphType + ": \"edges_list\" debe ser una lista de aristas."
            for edge in edgesList:
                errorMessage = Persistence._validateEdge(edge, graphType, labelsByGraph[graphType])
                if errorMessage:
                    return errorMessage
        return ""

    # One edge: both nodes are labels of its graph, times is feet then motorcycle,
    # and resistance and length are greater than 0. The graph is undirected.
    @staticmethod
    def _validateEdge(edge, graphType, labels):
        if not isinstance(edge, dict) or "node1" not in edge or "node2" not in edge:
            return graphType + ": cada arista debe ser un objeto con \"node1\" y \"node2\", sin listas anidadas."

        for key in ("node1", "node2"):
            node = edge.get(key)
            if not isinstance(node, str) or node not in labels:
                return graphType + ": \"" + key + "\" = " + str(node) + " no es el label de un vértice de " + graphType + "."
        edgeName = graphType + ": en la arista " + edge["node1"] + " - " + edge["node2"]

        times = edge.get("times")
        if (not isinstance(times, list) or len(times) != 2
                or not isinstance(times[0], dict) or list(times[0].keys()) != ["feet"]
                or not isinstance(times[1], dict) or list(times[1].keys()) != ["motorcycle"]
                or not Persistence._isNumber(times[0]["feet"])
                or not Persistence._isNumber(times[1]["motorcycle"])):
            return edgeName + ", \"times\" debe ser [{\"feet\": número}, {\"motorcycle\": número}]."

        for key in ("resistance", "length"):
            value = edge.get(key)
            if not Persistence._isNumber(value) or value <= 0:
                return edgeName + ", \"" + key + "\" debe ser un número mayor que 0."
        return ""
