# Problem II, simulation results analysis

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Problem_II.dealer_simulation import CarDealerSimulation

# Computes the performance metrics of
# a single run. 
class CarDealerMetrics:
    def __init__(self, results):
        self.results = results

    def avg_ending_inventory(self):
        endInvs = self.results["ending_inventory"]
        return sum(endInvs) / len(endInvs)
    
    def avg_ending_showroom(self):
        endShows = self.results["ending_showroom"]
        return sum(endShows) / len(endShows)

    def shortage_days(self):
        shortage = self.results["daily_shortage"]
        count = 0
        for i in shortage:
            if i != 0:
                count += 1

        return count
    
    def avg_net_profit(self):
        profits = self.results["daily_profit"]
        return sum(profits) / len(profits)

    
    # Computes the theoretical and experimental means
    # for the demand and lead time and returns a dict
    # with these values. 

    def theoretical_vs_experimental(self):
        demand_dist = self.results["demand_distribution"]
        lead_dist = self.results["lead_time_distribution"]
        demand_samples = self.results["daily_demand"]
        lead_samples = self.results["lead_times_sampled"]

        return {
            "demand": {
                "theoretical": demand_dist.theoreticalMean(),
                "experimental": demand_dist.experimentalMean(demand_samples)
            }, 
            "lead_time": {
                "theoretical": lead_dist.theoreticalMean(),
                "experimental": lead_dist.experimentalMean(lead_samples)
            }
        }
        
class CarDealerExperiment:
    def __init__(self, days=100, seeds=40):
        self.days = days  # holds simulation length
        self.seeds = seeds  # number of runs that get averaged 
        self.outcomes = {}  # for storing comparison outcomes
                            # to be used for finding best N

    def compare_N(self, values):
        self.outcomes = {} 
        for n in values:
            seeds_avg = []
            for s in range(1, self.seeds + 1, 1):
                sim = CarDealerSimulation(N=n, days=self.days, seed=s)
                results = sim.run()
                daily_profit = results["daily_profit"]
                average = sum(daily_profit) / len(daily_profit)
                seeds_avg.append(average)
            self.outcomes[n] = sum(seeds_avg) / len(seeds_avg)
            
        return self.outcomes

    def find_best_N(self):
        best_avg = -1000000000  # very small start (average could be negative)
        best_n = 0
        for n, average in self.outcomes.items():
            if self.outcomes[n] > best_avg:
                best_avg = self.outcomes[n]
                best_n = n

        return best_avg, best_n