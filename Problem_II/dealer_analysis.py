import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Problem_II.dealer_simulation import CarDealerSimulation


"""
Testing different values for N (the review period)
This tests which review period gives the best average profit
across different values for both N and the seed.
Testing across several seeds gives higher accuracy since testing
on just one would give the single best average for that random number.
"""

outcomes = {}

"""
outer loop -> testing each review period 
inner loop -> different seeds used for every review period value
why stop at 30? simulation length is 100 (no new results beyond 100)

"""
for n in range(1, 101, 1):
    seeds_avg = []
    for s in range(1, 41, 1):
        sim = CarDealerSimulation(N=n, days=100, seed=s)
        results = sim.run()
        daily_profit = results["daily_profit"]
        average = sum(daily_profit) / len(daily_profit)
        seeds_avg.append(average)
    outcomes[n] = sum(seeds_avg) / len(seeds_avg)

best_n = 0
best_avg = -1000000000000000  # very small value, average could very well be a negative number

for n, average in outcomes.items():
    if outcomes[n] > best_avg:
        best_avg = outcomes[n]
        best_n = n

print(f"The best value for n is {best_n} with an average profit of {best_avg}")