# selection.py

import numpy as np
import config


def fitness_function(phenotype, alpha, sigma):
    """
    Funkcja fitness: phi_alpha(p) = exp( -||p - alpha||^2 / (2*sigma^2) )
    :param phenotype: fenotyp osobnika (np.array)
    :param alpha: optymalny fenotyp (np.array)
    :param sigma: odchylenie (float) kontrolujące siłę selekcji
    """
    diff = phenotype - alpha
    dist_sq = np.sum(diff**2)
    return np.exp(-dist_sq / (2 * sigma**2))

def proportional_selection(population, alpha, sigma, current_pop):
    """
    Model proporcjonalny: 
      - P(rozmnożenia) = fitness / suma fitnessów
      - Generujemy nową populację wielkości N.
    Per-individual carbon is read from each Individual's .get_carbon().
    """
    individuals = population.get_individuals()
    fitnesses = []
    for ind in individuals:
        carbon = ind.get_carbon()
        if carbon <= 0:
            fitnesses.append(0.0)
        else:
            f = fitness_function(ind.get_phenotype(), alpha, sigma*(carbon/config.carbon))
            fitnesses.append(f)
    
    total_fitness = sum(fitnesses)
    if total_fitness == 0:
        # Jeśli całkowite fitness jest 0, to każdy osobnik dostaje równą szansę
        probabilities = [1.0 / len(individuals)] * len(individuals)
    else:
        probabilities = [f / total_fitness for f in fitnesses]

    new_individuals = []
    chosen_ids = []
    for i in range(current_pop): #range(min(current_pop, config.maxN-current_pop)):
         #[i % len(individuals)]
         #carbon = ind.get_carbon()
         #if carbon != 0 and np.random.rand() < config.carbon/carbon:
        chosen_idx = np.random.choice(range(len(individuals)), p=probabilities)
        if chosen_idx not in chosen_ids:
            chosen_ids.append(chosen_idx)
            #only one "division" per unit of time allowed; more fit->more chances to do the division but not more quickly
            new_individuals.append(individuals[chosen_idx])


    return new_individuals

def threshold_selection(population, alpha, sigma, threshold):
    """
    Model progowy:
      - Eliminujemy osobniki, których fitness < threshold.
      - Pozostałe przechodzą do kolejnej fazy (o ile nie przekroczymy N).
      - Jeśli liczba ocalałych > N, wtedy dodatkowa redukcja.
    Per-individual carbon is read from each Individual's .get_carbon().
    """
    individuals = population.get_individuals()
    survivors = []
    for ind in individuals:
        carbon = ind.get_carbon()
        if carbon <= 0:
            continue
        f = fitness_function(ind.get_phenotype(), alpha, sigma*(carbon/config.carbon))
        if f >= threshold:
            survivors.append(ind)
    return survivors