# petri.py

import config
from sector import Sector
from environment import Environment
from population import Population
from quadtree import QuadTree
import individual
import math
import random

class Petri:

    def __init__(self):

        self.sectors = [[Sector(Environment(alpha_init=config.alpha0, c=config.c, delta=config.delta), Population(0,config.n),i+1,j+1,0) for j in range(config.plate_length)] for i in range(config.plate_width)]


        for i in range(config.plate_width):
            for j in range(config.plate_length):
                if j >= 0:
                    s = config.sigmaa[0]
                    c = 0
                    if j >= 3:
                        s = config.sigmaa[1]
                        c = config.cc
                        if j >=6:
                            s = config.sigmaa[2]
                            c = config.cc*2
                            if j >= 9:
                                s = config.sigmaa[3]
                                c = config.cc*3
                                if j >= 12:
                                    s = config.sigmaa[4]
                                    c = config.cc*4
                self.sectors[i][j].correct_sigma(s)
                self.sectors[i][j].correct_alpha(c)
                #print("Sector ",i," ",j)

        self.sectors[config.lower_y][0].get_population().set_population(config.N,2,config.lower_y,config.upper_y,0,1)


    def run_all(self):

        # --- Build quadtree and update per-individual carbon ---
        all_inds = self.get_population()
        half_w = config.plate_length / 2   # x-axis (columns)
        half_h = config.plate_width / 2    # y-axis (rows)
        qt = QuadTree((half_w, half_h, half_w, half_h))
        for ind in all_inds:
            qt.insert(ind.get_coordinates())
        for ind in all_inds:
            ind.update_carbon(qt, config.carbon_radius)

        # --- Run sectors ---
        all_new_candidates = [] # All moved or spawned individuals
        
        big_sector_pop = [0 for i in range(0, int(config.plate_length/config.sector_length))]
        big_sector_spawn = [0 for i in range(0, int(config.plate_length/config.sector_length))]
        big_sector_mutations = [0 for i in range(0, int(config.plate_length/config.sector_length))]
        big_sector_deaths = [0 for i in range(0, int(config.plate_length/config.sector_length))]
        big_sector_og_pop = [0 for i in range(0, int(config.plate_length/config.sector_length))]


        for _ in self.sectors:
            for j, sec in enumerate(_):

                # NEW: run_sector returns (movable, spawned, local_pop_size, len_spawned, mutations, deaths, og_pop)
                tmp = sec.run_sector()
                
                movable = tmp[0]
                spawned = tmp[1]
                
                all_new_candidates.extend(movable)
                all_new_candidates.extend(spawned)

                # big_sector_pop will be updated AFTER global clipping
                # tmp[2] is local_pop_size which now only includes SURVIVORS
                
                big_sector_spawn[math.floor(j/3)] = big_sector_spawn[math.floor(j/3)] + tmp[3]
                big_sector_mutations[math.floor(j/3)] = big_sector_mutations[math.floor(j/3)] + tmp[4]
                big_sector_deaths[math.floor(j/3)] = big_sector_deaths[math.floor(j/3)] + tmp[5]
                big_sector_og_pop[math.floor(j/3)] = big_sector_og_pop[math.floor(j/3)] + tmp[6]

        # --- Global clipping ---
        survivors_count = len(self.get_population())
        allowed_count = max(0, config.maxN - survivors_count)
        
        if len(all_new_candidates) > allowed_count:
            # We must clip. To be fair, we shuffle.
            random.shuffle(all_new_candidates)
            all_new_candidates = all_new_candidates[:allowed_count]

        # --- Distribute new individuals ---
        for ind in all_new_candidates:
            y, x = ind.get_coordinates()
            # Ensure within bounds
            y = max(0, min(config.plate_width - 0.001, y))
            x = max(0, min(config.plate_length - 0.001, x))
            self.sectors[math.floor(y)][math.floor(x)].get_population().add_individual(ind)

        # --- Update final populations for return ---
        for i, _ in enumerate(self.sectors):
            for j, sec in enumerate(_):
                big_sector_pop[math.floor(j/3)] += sec.get_population().get_size()

        return big_sector_pop, big_sector_spawn, big_sector_mutations, big_sector_deaths, big_sector_og_pop


    def get_population(self):

        pop = []

        for _ in self.sectors:
            for sec in _:
                pop.extend(sec.get_population().get_individuals())

        return pop

    def get_big_sector_population(self, i) :

        pop = Population(0, config.n)

        for _ in self.sectors:
            for j, sec in enumerate(_):
                if math.floor(j/3) == i:
                    pop.add_individuals(sec.get_population().get_individuals())

        return pop.get_individuals()