
import random
# 1. Random Generator

class RandomGenerator:

    def __init__(self, seed=None):
        self.random = random.Random(seed)

    def nextDouble(self):
        return self.random.random()

# 2. Distribution

class Distribution:

    def __init__(self, values, probabilities):

        self.values = values
        self.probabilities = probabilities

        cumulative = 0
        self.cdf = []

        for probability in probabilities:
            cumulative += probability
            self.cdf.append(cumulative)

        self.cdf[-1] = 1.0

    def sample(self, random_number):

        for i in range(len(self.cdf)):
            if random_number < self.cdf[i]:
                return self.values[i]

        return self.values[-1]

    def theoreticalMean(self):

        return sum(
            value * probability
            for value, probability in zip(
                self.values, self.probabilities
            )
        )

    def experimentalMean(self, samples):

        if len(samples) == 0:
            return 0

        return sum(samples) / len(samples)

# 3. Calendar Table

class CalendarTable:

    def __init__(self, random_generator, distributions):

        self.random_generator = random_generator
        self.distributions = distributions

    # First 10 Bank Customers

    def showBank(self):

        table = []
        arrival_time = 0

        distribution = self.distributions["bank_interarrival"]

        for customer in range(1, 11):

            random_number = self.random_generator.nextDouble()

            interarrival = distribution.sample(random_number)

            arrival_time += interarrival

            table.append({
                "Customer": customer,
                "Random Number": random_number,
                "Inter-arrival Time": interarrival,
                "Arrival Time": arrival_time
            })

        return table

    # First 10 Car Dealer Days

    def showCarDealer(self):

        table = []

        distribution = self.distributions["car_demand"]

        for day in range(1, 11):

            random_number = self.random_generator.nextDouble()

            demand = distribution.sample(random_number)

            table.append({
                "Day": day,
                "Random Number": random_number,
                "Demand": demand
            })

        return table

# 4. Required Distributions

def create_distributions():

    return {

        "bank_interarrival": Distribution(
            [0, 1, 2, 3],
            [0.15, 0.25, 0.25, 0.35]
        ),

        "teller_service": Distribution(
            [2, 3, 4],
            [0.20, 0.30, 0.50]
        ),

        "customer_service": Distribution(
            [4, 6, 8],
            [0.20, 0.50, 0.30]
        ),

        "car_demand": Distribution(
            [0, 1, 2, 3],
            [0.20, 0.34, 0.36, 0.10]
        ),

        "car_lead_time": Distribution(
            [1, 2, 3],
            [0.40, 0.35, 0.25]
        )

    }
