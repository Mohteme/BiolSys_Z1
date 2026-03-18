# individual.py

import numpy as np
import config

class Individual:
    """
    Klasa opisująca pojedynczego osobnika.
    Przechowuje wektor fenotypu w n-wymiarowej przestrzeni.
    """
    def __init__(self, phenotype, coordinates):
        self.phenotype = phenotype
        self.coordinates = coordinates
        self.carbon = config.carbon  # initially full resources

    def get_phenotype(self):
        return self.phenotype

    def set_phenotype(self, new_phenotype):
        self.phenotype = new_phenotype

    def get_coordinates(self):
        return self.coordinates

    def set_coordinates(self, coordinates):
        self.coordinates = coordinates

    def get_carbon(self):
        return self.carbon

    def update_carbon(self, quadtree, radius):
        """Recalculate carbon based on the number of neighbours within *radius*."""
        neighbors = quadtree.query_radius(self.coordinates, radius)
        self.carbon = config.carbon - len(neighbors)