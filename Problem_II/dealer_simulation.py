# Problem II - Car Dealer Simulation
# Core simulation logic

from common.simulation_common import RandomGenerator, Distribution, create_distributions
from Problem_II.dealer_models import Showroom, Inventory, Order


class CarDealerSimulation:
    """
    Discrete-event style daily simulation for the car dealer.

    Daily cycle (as in the UML):
      1. Receive any orders that arrive today  -> fill showroom first, then inventory
      2. Sell demand                          -> inventory first, then showroom
      3. End of day: record holding cost, profit, shortage
      4. Every N days: place a new order = (capacity_showroom + capacity_inventory)
                       - (current showroom + current inventory) - units already in-transit
    """

    # costs from the project description
    PROFIT_PER_CAR = 10000
    HOLDING_COST_PER_CAR_PER_DAY = 1000
    ORDER_COST = 20000

    def __init__(self, N=3, days=100, seed=None):
        self.N = N                          # review period
        self.days = days                    # simulation length
        self.rng = RandomGenerator(seed)

        dists = create_distributions()
        self.demand_dist = dists["car_demand"]
        self.lead_time_dist = dists["car_lead_time"]

        # initial state from the problem statement
        self.showroom = Showroom(capacity=5, initial=4)
        self.inventory = Inventory(capacity=10, initial=3)

        # there is already an order of 5 cars scheduled to arrive after 2 days
        self.pending_orders = [Order(quantity=5, arrival_day=2)]

        # statistics we collect during the run
        self.ending_showroom = []
        self.ending_inventory = []
        self.daily_demand = []
        self.daily_sales = []
        self.daily_shortage = []
        self.daily_profit = []
        self.daily_holding = []
        self.order_costs = []
        self.lead_times_sampled = []
        self.units_ordered = []

        self.total_orders_placed = 0
        self.day_records = []

    def _units_in_transit(self):
        return sum(o.quantity for o in self.pending_orders)

    def _receive_orders(self, current_day):
        """
        At the beginning of the day, any order whose arrival_day <= current_day
        is received. Showroom is filled first, then inventory.
        """
        still_pending = []
        received_qty = 0

        for order in self.pending_orders:
            if order.has_arrived(current_day):
                remaining = order.quantity

                added_to_showroom = self.showroom.add_cars(remaining)
                remaining -= added_to_showroom

                if remaining > 0:
                    added_to_inventory = self.inventory.add_cars(remaining)
                    remaining -= added_to_inventory

                received_qty += (order.quantity - remaining)
            else:
                still_pending.append(order)

        self.pending_orders = still_pending
        return received_qty

    def _sell(self, demand):
        """
        Sell cars: inventory first, then showroom.
        Returns (sold, shortage)
        """
        remaining = demand
        sold = 0

        from_inv = self.inventory.remove_cars(remaining)
        sold += from_inv
        remaining -= from_inv

        if remaining > 0:
            from_show = self.showroom.remove_cars(remaining)
            sold += from_show
            remaining -= from_show

        shortage = remaining
        return sold, shortage

    def _place_order_if_needed(self, current_day):
        """
        Every N days we review and place an order to bring the system
        back to full capacity, taking into account units already in transit.
        """
        if current_day % self.N != 0:
            return None

        target = self.showroom.capacity + self.inventory.capacity   # 15
        on_hand = self.showroom.units + self.inventory.units
        in_transit = self._units_in_transit()

        order_qty = target - on_hand - in_transit

        if order_qty <= 0:
            return None

        rn = self.rng.nextDouble()
        lead = self.lead_time_dist.sample(rn)
        self.lead_times_sampled.append(lead)

        arrival_day = current_day + lead
        new_order = Order(quantity=order_qty, arrival_day=arrival_day)
        self.pending_orders.append(new_order)

        self.total_orders_placed += 1
        self.units_ordered.append(order_qty)
        self.order_costs.append(self.ORDER_COST)

        return new_order

    def run(self, days=None, N=None):
        """
        Run the simulation for the given number of days.
        If N is supplied it overrides the review period.
        Returns a dictionary of collected statistics.
        """
        if days is not None:
            self.days = days
        if N is not None:
            self.N = N

        # reset state for a clean run
        self.showroom = Showroom(capacity=5, initial=4)
        self.inventory = Inventory(capacity=10, initial=3)
        self.pending_orders = [Order(quantity=5, arrival_day=2)]

        self.ending_showroom = []
        self.ending_inventory = []
        self.daily_demand = []
        self.daily_sales = []
        self.daily_shortage = []
        self.daily_profit = []
        self.daily_holding = []
        self.order_costs = []
        self.lead_times_sampled = []
        self.units_ordered = []
        self.total_orders_placed = 0
        self.day_records = []

        for day in range(1, self.days + 1):

            # 1. receive orders that arrive today
            received = self._receive_orders(day)

            # 2. sample daily demand and sell
            rn = self.rng.nextDouble()
            demand = self.demand_dist.sample(rn)
            sold, shortage = self._sell(demand)

            # 3. end-of-day costs / profit
            holding = (self.showroom.units + self.inventory.units) * self.HOLDING_COST_PER_CAR_PER_DAY
            profit_from_sales = sold * self.PROFIT_PER_CAR

            # 4. review / place order every N days
            placed = self._place_order_if_needed(day)
            order_cost_today = self.ORDER_COST if placed is not None else 0

            net_day = profit_from_sales - holding - order_cost_today

            # record
            self.ending_showroom.append(self.showroom.units)
            self.ending_inventory.append(self.inventory.units)
            self.daily_demand.append(demand)
            self.daily_sales.append(sold)
            self.daily_shortage.append(1 if shortage > 0 else 0)
            self.daily_profit.append(net_day)
            self.daily_holding.append(holding)

            self.day_records.append({
                "day": day,
                "received": received,
                "demand": demand,
                "sold": sold,
                "shortage": shortage,
                "showroom_end": self.showroom.units,
                "inventory_end": self.inventory.units,
                "in_transit": self._units_in_transit(),
                "holding_cost": holding,
                "order_placed": placed.quantity if placed else 0,
                "order_cost": order_cost_today,
                "net_profit": net_day
            })

        return self.get_raw_results()

    def get_raw_results(self):
        """Everything Person 5 will need for metrics and experiments."""
        return {
            "N": self.N,
            "days": self.days,
            "ending_showroom": list(self.ending_showroom),
            "ending_inventory": list(self.ending_inventory),
            "daily_demand": list(self.daily_demand),
            "daily_sales": list(self.daily_sales),
            "daily_shortage": list(self.daily_shortage),
            "daily_profit": list(self.daily_profit),
            "daily_holding": list(self.daily_holding),
            "order_costs": list(self.order_costs),
            "lead_times_sampled": list(self.lead_times_sampled),
            "units_ordered": list(self.units_ordered),
            "total_orders_placed": self.total_orders_placed,
            "day_records": list(self.day_records),
            "demand_distribution": self.demand_dist,
            "lead_time_distribution": self.lead_time_dist
        }


if __name__ == "__main__":
    print("=== Quick smoke test for CarDealerSimulation ===\n")

    sim = CarDealerSimulation(N=3, days=30, seed=42)
    results = sim.run()

    print(f"Ran {results['days']} days with N={results['N']}")
    print(f"Total orders placed : {results['total_orders_placed']}")
    print(f"Avg ending showroom : {sum(results['ending_showroom'])/len(results['ending_showroom']):.2f}")
    print(f"Avg ending inventory: {sum(results['ending_inventory'])/len(results['ending_inventory']):.2f}")
    print(f"Shortage days       : {sum(results['daily_shortage'])}")
    print(f"Total net profit    : {sum(results['daily_profit']):,.0f} LE")
    print(f"Lead times sampled  : {results['lead_times_sampled']}")
    print()

    print("First 10 day records:")
    for rec in results["day_records"][:10]:
        print(rec)