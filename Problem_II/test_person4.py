import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.simulation_common import RandomGenerator, create_distributions
from Problem_II.dealer_models import Showroom, Inventory, Order
from Problem_II.dealer_simulation import CarDealerSimulation


def test_models():
    print("=" * 50)
    print("1. Testing Models (Showroom / Inventory / Order)")
    print("=" * 50)

    show = Showroom(capacity=5, initial=4)
    inv = Inventory(capacity=10, initial=3)

    print(f"  Initial: {show}, {inv}")
    assert show.units == 4 and inv.units == 3

    # add cars – showroom should only take 1 more
    added = show.add_cars(3)
    print(f"  Tried to add 3 to showroom, actually added {added}")
    assert added == 1 and show.units == 5

    # remove from inventory
    removed = inv.remove_cars(2)
    print(f"  Removed 2 from inventory, got {removed}")
    assert removed == 2 and inv.units == 1

    # order
    order = Order(quantity=5, arrival_day=2)
    print(f"  {order}")
    assert order.has_arrived(2) is True
    assert order.has_arrived(1) is False

    print("  Models OK\n")


def test_single_run():
    print("=" * 50)
    print("2. Single simulation run (N=3, 50 days, seed=42)")
    print("=" * 50)

    sim = CarDealerSimulation(N=3, days=50, seed=42)
    results = sim.run()

    print(f"  Days simulated     : {results['days']}")
    print(f"  Review period N    : {results['N']}")
    print(f"  Total orders       : {results['total_orders_placed']}")
    print(f"  Avg end showroom   : {sum(results['ending_showroom'])/len(results['ending_showroom']):.3f}")
    print(f"  Avg end inventory  : {sum(results['ending_inventory'])/len(results['ending_inventory']):.3f}")
    print(f"  Shortage days      : {sum(results['daily_shortage'])}")
    print(f"  Total net profit   : {sum(results['daily_profit']):,.0f} LE")
    print(f"  Lead times sample  : {results['lead_times_sampled']}")
    print(f"  Units ordered      : {results['units_ordered']}")

    # basic sanity checks
    assert len(results["ending_showroom"]) == 50
    assert len(results["daily_demand"]) == 50
    assert all(0 <= s <= 5 for s in results["ending_showroom"])
    assert all(0 <= i <= 10 for i in results["ending_inventory"])
    assert sum(results["daily_sales"]) + sum(r["shortage"] for r in results["day_records"]) \
           == sum(results["daily_demand"])

    print("  Single run OK\n")
    return results


def test_initial_order_arrives():
    print("=" * 50)
    print("3. Check that the initial order (5 cars, day 2) arrives correctly")
    print("=" * 50)

    sim = CarDealerSimulation(N=3, days=5, seed=99)
    results = sim.run()

    # day 1: no arrival yet
    # day 2: order of 5 arrives
    rec1 = results["day_records"][0]
    rec2 = results["day_records"][1]

    print(f"  Day 1 end: show={rec1['showroom_end']}, inv={rec1['inventory_end']}, received={rec1['received']}")
    print(f"  Day 2 end: show={rec2['showroom_end']}, inv={rec2['inventory_end']}, received={rec2['received']}")

    assert rec2["received"] == 5, "Initial order of 5 should arrive on day 2"
    print("  Initial order arrival OK\n")


def test_order_policy():
    print("=" * 50)
    print("4. Order policy – order = 15 - on_hand - in_transit")
    print("=" * 50)

    sim = CarDealerSimulation(N=3, days=30, seed=7)
    results = sim.run()

    for rec in results["day_records"]:
        if rec["order_placed"] > 0:
            print(f"  Day {rec['day']}: ordered {rec['order_placed']} "
                  f"(show={rec['showroom_end']}, inv={rec['inventory_end']}, "
                  f"in_transit after order={rec['in_transit']})")

    print("  Order policy inspection done\n")


def test_different_N():
    print("=" * 50)
    print("5. Quick comparison of different N values (for Person 5 later)")
    print("=" * 50)

    for n in [2, 3, 4, 5, 6]:
        sim = CarDealerSimulation(N=n, days=100, seed=42)
        res = sim.run()
        avg_profit = sum(res["daily_profit"]) / res["days"]
        shortage = sum(res["daily_shortage"])
        print(f"  N={n}: avg daily profit={avg_profit:,.0f} LE, shortage days={shortage}")

    print("  Different N runs OK\n")


def test_theoretical_vs_experimental_demand():
    print("=" * 50)
    print("6. Demand distribution theoretical vs experimental mean")
    print("=" * 50)

    sim = CarDealerSimulation(N=3, days=5000, seed=123)
    results = sim.run()

    theo = results["demand_distribution"].theoreticalMean()
    exp = results["demand_distribution"].experimentalMean(results["daily_demand"])

    print(f"  Theoretical mean demand : {theo:.4f}")
    print(f"  Experimental mean demand: {exp:.4f}")
    print(f"  Difference              : {abs(theo - exp):.4f}")

    assert abs(theo - exp) < 0.05, "Experimental demand mean drifted too far"
    print("  Demand mean comparison OK\n")


if __name__ == "__main__":
    print("\n********** PERSON 4 – FULL TEST SUITE **********\n")

    test_models()
    test_single_run()
    test_initial_order_arrives()
    test_order_policy()
    test_different_N()
    test_theoretical_vs_experimental_demand()

    print("=" * 50)
    print("ALL PERSON 4 TESTS PASSED")
    print("=" * 50) 
