"""Flow of the "Generar con IA" button: builds the prompt, calls the model
and checks that its answer follows the scenario JSON schema.

It never imports pygame nor the Groq SDK: the chat client and the
persistence object are received already built (dependency inversion),
so they can be replaced by fakes in tests. The scenario JSON schema is
read from data/scenario_schema.txt."""

import os


class AIOrchestrator:
    def __init__(self, client, model, persistence):
        self._client = client            # chat client already built (groq.Groq)
        self._model = model              # model name, read from the .env file
        self._persistence = persistence  # validates the scenario JSON schema (Persistence)
        # path of the scenario JSON schema, built from this file so it works from any working directory
        self._schemaPath = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                        "data", "scenario_schema.txt")
        self._schema = None              # text of the schema, read from schemaPath on first use
        self._response = None            # content of "choices" from the last model call
        self._errorMessage = ""          # why the last generation failed, "" if it did not

    # Getters and setters
    def getClient(self):
        return self._client

    def setClient(self, client):
        self._client = client

    def getModel(self):
        return self._model

    def setModel(self, model):
        self._model = model

    def getPersistence(self):
        return self._persistence

    def setPersistence(self, persistence):
        self._persistence = persistence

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

    # Flow
    def generateScenario(self):
        """Run the whole flow, called by GameController.createWithAI.
        Return True when the model answered with a valid scenario (it is left
        in response). Otherwise return False and leave the reason in errorMessage."""
        self._response = None
        self._errorMessage = ""

        # 1. Prompt construction
        try:
            schema = self.loadSchema()
        except OSError as error:     # missing or unreadable schema file
            self._errorMessage = "Could not read the JSON schema: " + str(error)
            return False
        prompt = self.buildPrompt(schema)

        # 2. Model call
        try:
            self._response = self.callModel(prompt)
        except Exception as error:   # network, invalid API key, rate limit...
            self._errorMessage = "Model call failed: " + str(error)
            return False

        # 3. Schema verification / 4. Valid JSON schema
        return self.verifySchema(self._response)

    def loadSchema(self):
        """Read the scenario JSON schema from schemaPath the first time and keep it."""
        if self._schema is None:
            with open(self._schemaPath, encoding="utf-8") as schemaFile:
                self._schema = schemaFile.read()
        return self._schema

    def buildPrompt(self, schema):
        """1. Build and return the user prompt sent to the model.
        It contains the schema (with its rules for vertex types and edge labels)
        and the instructions to generate a complete scenario: the configuration
        parameters, the MAZE and ELEVATED graphs and their edges."""
        return (
            "Generate a complete scenario for the WarGraph game as a single JSON object.\n"
            "\n"
            "The JSON must follow exactly the schema below. In the schema, expressions such as "
            "\"number > 1\" or \"0 <= number <= 360\" are constraints on the value, not literal text, "
            "and \"...\" means that the list can contain more items with the same shape. "
            "Follow every rule listed after the schema.\n"
            "\n"
            "SCHEMA:\n"
            + schema + "\n"
            "\n"
            "Additional instructions:\n"
            "1. \"params\": include the six configuration objects, in the same order as in the schema, "
            "each with its single key and a value that satisfies its constraint.\n"
            "2. \"graphs\": exactly two graphs, one with \"type\": \"MAZE\" and one with \"type\": \"ELEVATED\". "
            "Inside each graph, every \"id\" and every \"label\" is unique, and \"coordinates\" are two "
            "numbers greater than 0.\n"
            "3. Vertex \"type\" is a single string, never a list.\n"
            "   - MAZE: exactly one \"IN\" (the entry of the maze), exactly one \"OUT\" (the exit of "
            "the maze) and every other vertex is \"NORMAL\".\n"
            "   - ELEVATED: exactly one \"BASE\" and every other vertex is \"NORMAL\". "
            "Do not use \"TOWER\" or \"CANDIDATE\".\n"
            "4. \"edges\": exactly two objects, one with \"graph_type\": \"MAZE\" and one with "
            "\"graph_type\": \"ELEVATED\". Each \"edges_list\" is a flat list of edge objects, with no "
            "nested lists.\n"
            "   - \"node1\" and \"node2\" are the \"label\" of vertexes of the graph named in \"graph_type\". "
            "Graphs are undirected, so their order does not matter.\n"
            "   - \"times\" has exactly two objects in this order: {\"feet\": number} and "
            "{\"motorcycle\": number}.\n"
            "   - \"resistance\" and \"length\" are numbers greater than 0.\n"
            "5. Answer only with the JSON object: no comments, no \"...\", no markdown and no extra text."
        )

    def callModel(self, prompt):
        """2. Call the model with two messages: a system one that says how to
        answer and a user one with the prompt. Return the content of "choices"."""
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
            response_format={"type": "json_object"},   # JSON mode: the answer is always a JSON object
        )
        return completion.choices[0].message.content

    def verifySchema(self, content):
        """3. Ask Persistence to check the JSON schema of the answer.
        Persistence.validateSchema returns the error message, or "" when valid.
        4. Return True if the schema is valid; otherwise keep the error message."""
        errorMessage = self._persistence.validateSchema(content)
        if errorMessage:
            self._errorMessage = errorMessage
            return False
        return True
