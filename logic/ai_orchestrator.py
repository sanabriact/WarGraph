import json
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
    async def generateScenario(self):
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
            self._response = await self.callModel(prompt, timeout=self._client.timeout)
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
            "5. Omit the optional convoy field. Its composition is requested separately at match start.\n"
            "6. Answer only with the JSON object: no comments, no \"...\", no markdown and no extra text."
        )

    def buildConvoyPrompt(self, deployedSoldiers):
        return (
            "Choose a varied convoy for a WarGraph match with "
            + str(deployedSoldiers) + " defenders already in towers. "
            'Return only a JSON object of the form {"convoy":{"tanks":2,"trucks":1,"robots":3}}. '
            "Choose your own counts. Each must be a non-negative integer. "
            "Use 1 to 256 machines in total and keep the formation appropriate for the defenders."
        )

    async def generateConvoy(self, deployedSoldiers):
        prompt = self.buildConvoyPrompt(deployedSoldiers)
        
        try:
            content = await self.callModel(prompt, timeout=None)
        except Exception:
            raise ValueError("No se pudo obtener el convoy de Groq.") from None

        try:
            data = json.loads(content)
            if not isinstance(data, dict) or data.keys() != {"convoy"}:
                raise ValueError
        except (TypeError, ValueError, RecursionError):
            raise ValueError("Groq devolvió una composición de convoy inválida.") from None

        counts = data["convoy"]
        errorMessage = Persistence.validateConvoy(counts)
        
        if errorMessage:
            raise ValueError(errorMessage)
        
        if sum(counts.values()) > 256:
            raise ValueError("Groq devolvió más de 256 máquinas en una formación generada.")
        
        return counts

    # Call the model with the AI role.
    async def callModel(self, prompt, timeout):
        completion = await self._client.chat.completions.create(
            model=self._model,
            messages=self._messages(prompt),
            response_format={"type": "json_object"},
            timeout=timeout,
        )
        return completion.choices[0].message.content

    async def close(self):
        await self._client.close()

    def _messages(self, prompt):
        return [
            {
                "role": "system",
                "content": "You generate game scenarios. Answer only with a single valid JSON object "
                           "that follows the schema given by the user, with no extra text and no markdown.",
            },
            {"role": "user", "content": prompt},
        ]

    # Call Persistence to check the JSON schema of the answer.
    def verifySchema(self, content):
        errorMessage = Persistence.validateSchema(content)
        if errorMessage:
            self._errorMessage = errorMessage
            return False
        return True
