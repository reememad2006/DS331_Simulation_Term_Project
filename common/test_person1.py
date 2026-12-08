
from common.simulation_common import (
    RandomGenerator,
    Distribution,
    CalendarTable,
    create_distributions
)

print("========== TEST PERSON 1 ==========")

# 1. Test Random Generator
print("\n1. Random Generator Test")

rng = RandomGenerator(seed=42)

for i in range(5):
    print("Random Number:", rng.nextDouble())


# 2. Test Distributions
print("\n2. Distribution Test")

distributions = create_distributions()

for name, dist in distributions.items():

    print("\n", name)

    print("Values:", dist.values)
    print("Probabilities:", dist.probabilities)
    print("CDF:", dist.cdf)

    print("Theoretical Mean:", dist.theoreticalMean())


# 3. Test Experimental Mean
print("\n3. Experimental Mean Test")

rng = RandomGenerator(seed=42)

for name, dist in distributions.items():

    samples = []

    for i in range(10000):
        random_number = rng.nextDouble()
        samples.append(dist.sample(random_number))

    print(
        name,
        "Theoretical:",
        round(dist.theoreticalMean(), 3),
        "Experimental:",
        round(dist.experimentalMean(samples), 3)
    )

# 4. Test Calendar Tables
print("\n4. Calendar Table Test")

rng = RandomGenerator(seed=42)

calendar = CalendarTable(rng, distributions)

bank_table = calendar.showBank()
for row in bank_table:
    print(row)

car_table = calendar.showCarDealer()
for row in car_table:
    print(row)
    
print("\nBank Customers:", len(bank_table))
print("Car Dealer Days:", len(car_table))

print("\n== TEST FINISHED ==")
