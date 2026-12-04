import random
from logic.persistence import Persistence

# Class that calls the GROQ API key and returns a valid JSON schema.
class AIOrchestrator:
    def __init__(self, client, model):
        self._client = client            # chat client already built with Groq
        self._model = model              # model name, read from the .env file 
        self._schemaPath = "data/scenario_schema.txt"
        self._schema = None              
        self._response = None            
        self._errorMessage = ""          
        
    # Getters and setters
    def getClient(self):
        return self._client

    def setClient(self, client):
        self._client = client

    def getModel(self):
        return self._model

    def setModel(self, model):
        self._model = model

    def getSchemaPath(self):
        return self._schemaPath

    def setSchemaPath(self, schemaPath):
        self._schemaPath = schemaPath

    def getSchema(self):
        return self._schema

    def setSchema(self, schema):
        self._schema = schema

    def getResponse(self):
        return self._response

    def setResponse(self, response):
        self._response = response

    def getErrorMessage(self):
        return self._errorMessage

    def setErrorMessage(self, errorMessage):
        self._errorMessage = errorMessage

    # Principal flow
    def generateScenario(self):
        self._response = None
        self._errorMessage = ""

        # Prompt construction
        try:
            schema = self.loadSchema()
        except (FileNotFoundError, PermissionError, UnicodeDecodeError) as error:
            self._errorMessage = "Could not read the JSON schema: " + str(error)
            return False
        
        randomChoice = random.randint(1,2)
        prompt = self.buildPrompt(schema, randomChoice)

        # Model call
        try:
            self._response = self.callModel(prompt)
        except Exception as error:
            self._errorMessage = "Model call failed: " + str(error)
            return False

        # Schema verification
        return self.verifySchema(self._response)

    # Read the scenario JSON schema from schemaPath the first time and keep it
    def loadSchema(self):
        if self._schema is None:
            with open(self._schemaPath, "r", encoding="utf-8") as file:
                self._schema = file.read()
                
        return self._schema

    # Build and return the user prompt sent to the model.
    def buildPrompt(self, schema, random):
        if random == 1:
            graphsInstruction = (
                "\"graphs\": exactly one graph with \"type\": \"MAZE\". "
                "Do not generate an ELEVATED graph.\n"
            )
            edgesInstruction = (
                "\"edges\": exactly one object with \"graph_type\": \"MAZE\". "
                "Do not generate edges for an ELEVATED graph.\n"
            )
        else:
            graphsInstruction = (
                "\"graphs\": exactly two graphs, one with \"type\": \"MAZE\" "
                "and one with \"type\": \"ELEVATED\".\n"
            )
            edgesInstruction = (
                "\"edges\": exactly two objects, one with \"graph_type\": \"MAZE\" "
                "and one with \"graph_type\": \"ELEVATED\".\n"
            )

        return (
            "Generate a scenario for the WarGraph game as a single JSON object.\n"
            "\n"
            "The JSON must follow exactly the schema below, except for the number "
            "of graphs and edge groups, which is defined in the additional instructions. "
            "In the schema, expressions such as "
            "\"number > 1\" or \"0 <= number <= 360\" are constraints on the value, not literal text, "
            "and \"...\" means that the list can contain more items with the same shape. "
            "Follow every rule listed after the schema.\n"
            "\n"
            "SCHEMA:\n"
            + schema + "\n"
            "\n"
            "Additional instructions:\n"
            "1. \"params\": include every configuration object of the schema, in the same order, "
            "each with its single key and a value that satisfies its constraint.\n"
            "2. " + graphsInstruction +
            "Inside each generated graph, every \"id\" and every \"label\" is unique, and \"coordinates\" are two "
            "numbers greater than 0.\n"
            "3. Vertex \"type\" is a single string, never a list.\n"
            "   - MAZE: exactly one \"IN\" (the entry of the maze), exactly one \"OUT\" (the exit of "
            "the maze) and every other vertex is \"NORMAL\".\n"
            "   - ELEVATED, only if required: exactly one \"BASE\" and every other vertex is \"NORMAL\". "
            "Do not use \"TOWER\" or \"CANDIDATE\". "
            "Every ELEVATED vertex has \"height\" (number >= 0) and \"watch_radius\" (number > 0), in metres.\n"
            "4. " + edgesInstruction +
            "Each \"edges_list\" is a flat list of edge objects, with no nested lists.\n"
            "   - \"node1\" and \"node2\" are the \"label\" of vertexes of the graph named in \"graph_type\". "
            "Graphs are undirected, so their order does not matter.\n"
            "   - MAZE edges are corridors with only \"length\" and \"velocity\", both numbers greater than 0. "
            "They never have \"resistance\" or \"times\".\n"
            "   - ELEVATED edges are bridges: \"times\" has exactly two objects in this order: {\"feet\": number} and "
            "{\"motorcycle\": number}, and \"resistance\" and \"length\" are numbers greater than 0.\n"
            "5. Answer only with the JSON object: no comments, no \"...\", no markdown and no extra text."
        )

    # Call the model with the AI role.
    def callModel(self, prompt):
        completion = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {
                    "role": "system",
                    "content": "You generate game scenarios. Answer only with a single "
                               "valid JSON object that follows the schema given by the "
                               "user, with no extra text and no markdown.",
                },
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
        )
        return completion.choices[0].message.content

    # Call Persistence to check the JSON schema of the answer.
    def verifySchema(self, content):
        errorMessage = Persistence.validateSchema(content)
        if errorMessage:
            self._errorMessage = errorMessage
            return False
        return True