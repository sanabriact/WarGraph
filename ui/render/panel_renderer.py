# Draws the side panel of the "game" screen: the map editor and the tower planning.
# It only reads the state it receives; the buttons of the panel are drawn by Game.
class PanelRenderer:
    def __init__(self, titleFont, textFont):
        self._titleFont = titleFont   # panel title
        self._textFont = textFont     # statuses, instructions and results

    def getTitleFont(self):
        return self._titleFont

    def setTitleFont(self, titleFont):
        self._titleFont = titleFont

    def getTextFont(self):
        return self._textFont

    def setTextFont(self, textFont):
        self._textFont = textFont

    # Panel of the map editor. editMode: "select", "MAZE", "ELEVATED" or "finished".
    def drawEditor(self, screen, panel, editMode, errorMessage):
        screen.fill((30, 28, 42), panel)
        x = panel.left + 20
        screen.blit(self._titleFont.render("Editor de mapa", True, (248, 237, 208)), (x, 26))

        statuses = {
            "select": "Selecciona un grafo",
            "MAZE": "Editando el laberinto",
            "ELEVATED": "Editando el grafo elevado",
            "finished": "Creación finalizada",
        }
        screen.blit(self._textFont.render(statuses[editMode], True, (246, 198, 98)), (x, 75))

        if editMode in ("MAZE", "ELEVATED"):
            self._drawText(screen, panel, "Haz clic para crear un nodo. Arrastra entre dos nodos para crear o editar su arista.", 380)
        if editMode == "MAZE":
            self._drawText(screen, panel, "Sobre un nodo, pulsa I para marcar IN u O para marcar OUT.", 465)
        if errorMessage:
            self._drawText(screen, panel, errorMessage, 550, (255, 152, 143))

    # Panel of the tower planning: TE, chosen towers, total coverage and the S(p) rounds.
    def drawPlanning(self, screen, panel, planner, errorMessage):
        screen.fill((30, 28, 42), panel)
        x = panel.left + 20
        screen.blit(self._titleFont.render("Plan de torres", True, (248, 237, 208)), (x, 26))

        towerCount = len(planner.getTowerLabels())
        percentage = 0.0
        if planner.getTotalLength() > 0:
            percentage = 100 * planner.getTotalCoverage() / planner.getTotalLength()

        y = 75
        y = self._drawText(screen, panel, f"Árbol mínimo TE (a pie): {len(planner.getSupplyTree())} aristas", y, (246, 198, 98))
        y = self._drawText(screen, panel, f"Torres elegidas: {towerCount} de máximo {planner.getMaxTowers():g}", y)
        y = self._drawText(
            screen, panel,
            f"Cobertura: {planner.getTotalCoverage():.1f} m de {planner.getTotalLength():.1f} m ({percentage:.1f} %)",
            y,
        )
        y = self._drawText(screen, panel, "Rojo: árbol TE. Violeta: corredores vigilados.", y + 8, (190, 186, 178))

        y += 12
        if towerCount == 0:
            y = self._drawText(
                screen, panel,
                "Ninguna posición vigila corredores: ningún punto medio está dentro de su radio RV.",
                y, (255, 152, 143),
            )
        else:
            y = self._drawText(screen, panel, "Rondas de S(p) = C(p) / (1 + DT / D0):", y, (246, 198, 98))
            number = 1
            for result in planner.getRounds():
                line = (f"{number}. {result['label']}  S={result['score']:.2f}  "
                        f"C={result['coverage']:.1f} m  DT={result['treeTime']:.1f} s")
                y = self._drawText(screen, panel, line, y)
                number += 1

        if errorMessage:
            self._drawText(screen, panel, errorMessage, y + 12, (255, 152, 143))

    # Draw message wrapped to the width of the panel; return the y under the last line.
    def _drawText(self, screen, panel, message, y, color=(224, 221, 215)):
        x = panel.left + 20
        maxWidth = panel.right - x - 20
        line = ""
        for word in message.split():
            candidate = (line + " " + word).strip()
            if line and self._textFont.size(candidate)[0] > maxWidth:
                screen.blit(self._textFont.render(line, True, color), (x, y))
                y += self._textFont.get_linesize()
                line = word
            else:
                line = candidate

        screen.blit(self._textFont.render(line, True, color), (x, y))
        return y + self._textFont.get_linesize()
