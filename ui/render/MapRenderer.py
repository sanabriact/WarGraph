import pygame

# Class for rendering map, graph, nodes and so visual objects.
class MapRenderer:
    def __init__(self, parts, terrain, mapArea):
        self.parts = parts
        self.terrain = pygame.Surface(terrain)
        self.mapArea = pygame.Rect(mapArea)
        
    """ PENDIENTE
    Métodos draw del diagrama de clases del Drive.
    """