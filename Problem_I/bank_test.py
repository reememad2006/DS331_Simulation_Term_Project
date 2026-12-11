"""Verification suite for BankSimulation invariants, routing rules, and server configurations.

Run from the project root:
    python -m Problem_I.bank.test
"""

from Problem_I.bank_models import CustomerType, ServerType
from Problem_I.bank_simulation import BankSimulation

SHORT_RUN_CUSTOMERS = 20
SHORT_RUN_SEED = 1
LONG_RUN_CUSTOMERS = 1000
COMPARISON_SEEDS = (1, 3, 7, 42, 99)

# Replace these placeholder rows with the verified values from your earlier output
# and paper table for seed=SHORT_RUN_SEED:
# (rnd_interarrival, rnd_cust_type, rnd_service_time, arrival_time)
EXPECTED_FIRST_CUSTOMERS = (
    # (0.1234, 0.5678, 0.9012, 0),
    # ...
)


def print_simulation_table(sim, extra_server_type):
    """Print server assignments, customer timelines, and service counts for a run."""
    for s in sim.servers:
        print(s.server_type, s.server_id)

    print(f"EXTRA SERVER TYPE: {extra_server_type}\n")
    for c in sim.customers:
        print(
            c.cust_id,
            c.cust_type.name,
            c.server_type.name,
            c.arrival_time,
            c.service_start_time,
            c.service_end_time,
            c.waiting_time(),
        )

    for s in sim.servers:
        print(s.server_type.name, s.server_id, s.customers_served)
    print("------------------------------------\n")


def check_basic_invariants(sim):
    """Verify queue limits, total customers served, and valid service timestamps."""
    assert sim.queues[ServerType.DRIVE_IN].max_length <= 2
    assert sum(s.customers_served for s in sim.servers) == sim.num_simulation_customers
    for c in sim.customers:
        assert c.service_start_time >= c.arrival_time
        assert c.service_end_time == c.service_start_time + c.service_time


def check_arrival_chain(customers):
    """Verify customer 1 arrives at 0 and each subsequent arrival equals prior arrival plus interarrival."""
    assert customers[0].arrival_time == 0
    for prev, curr in zip(customers, customers[1:]):
        assert curr.arrival_time == prev.arrival_time + curr.interarrival_time


def check_idle_time_identity(sim):
    """Verify that busy time plus idle time equals simulation end time for every server."""
    for s in sim.servers:
        assert s.total_busy_time + s.total_idle_time == sim.end_time


def check_same_customers(baseline_customers, scenario_customers):
    """Verify that customer arrivals, interarrivals, and random draws match baseline row by row."""
    assert len(baseline_customers) == len(scenario_customers)
    for base, scen in zip(baseline_customers, scenario_customers):
        assert base.interarrival_time == scen.interarrival_time
        assert base.arrival_time == scen.arrival_time
        assert base.cust_type == scen.cust_type
        assert base.service_time == scen.service_time
        assert base.rnd_interarrival == scen.rnd_interarrival
        assert base.rnd_cust_type == scen.rnd_cust_type
        assert base.rnd_service_time == scen.rnd_service_time


def check_stream_regression(customers):
    """Verify the first customers' random draws and arrivals match verified reference values."""
    if not EXPECTED_FIRST_CUSTOMERS:
        return
    for cust, expected in zip(customers, EXPECTED_FIRST_CUSTOMERS):
        exp_rnd_inter, exp_rnd_type, exp_rnd_service, exp_arrival = expected
        assert cust.rnd_interarrival == exp_rnd_inter
        assert cust.rnd_cust_type == exp_rnd_type
        assert cust.rnd_service_time == exp_rnd_service
        assert cust.arrival_time == exp_arrival


def count_waiting_drive_in(customers, current_index):
    """Count prior drive-in customers whose service had not yet started at arrival_time."""
    arrival = customers[current_index].arrival_time
    return sum(
        1
        for prev in customers[:current_index]
        if prev.server_type == ServerType.DRIVE_IN and prev.service_start_time > arrival
    )


def check_routing_rule(customers, require_overflow=False):
    """Verify customer routing rules and ensure cash customers never route to customer service."""
    inside_count = 0
    for i, c in enumerate(customers):
        if c.cust_type == CustomerType.ACCOUNT:
            assert c.server_type == ServerType.CUSTOMER_SERVICE
            continue

        assert c.cust_type == CustomerType.CASH
        waiting = count_waiting_drive_in(customers, i)
        if c.server_type == ServerType.INSIDE:
            assert waiting == 2
            inside_count += 1
        elif c.server_type == ServerType.DRIVE_IN:
            assert waiting < 2
        else:
            raise AssertionError(f"CASH customer routed to unexpected server: {c.server_type}")

    if require_overflow:
        assert inside_count > 0, "Long run produced no INSIDE overflow customers; routing check was vacuous"


def average_wait(num_customers, seed, extra_server_type):
    """Run a simulation with the given parameters and return the mean customer wait time."""
    sim = BankSimulation(num_customers, seed)
    sim.run(extra_server_type=extra_server_type)
    waits = [c.waiting_time() for c in sim.customers]
    return sum(waits) / len(waits)


def check_no_scenario_worse_than_baseline():
    """Verify across multiple seeds that adding servers improves or maintains mean wait time."""
    for seed in COMPARISON_SEEDS:
        baseline_wait = average_wait(LONG_RUN_CUSTOMERS, seed, None)

        # Adding INSIDE or CUSTOMER_SERVICE does not alter routing decisions,
        # so extra capacity can never increase average wait time.
        for extra in (ServerType.INSIDE, ServerType.CUSTOMER_SERVICE):
            scenario_wait = average_wait(LONG_RUN_CUSTOMERS, seed, extra)
            assert scenario_wait <= baseline_wait, (
                f"Seed {seed}: {extra.name} wait ({scenario_wait:.4f}) "
                f"> baseline ({baseline_wait:.4f})"
            )

        # An extra DRIVE_IN server changes overflow routing: fewer cars spill over to the
        # inside teller, so some cars wait at drive-in instead of getting served immediately
        # inside. It passes on these seeds, though an increase is theoretically possible.
        drive_in_wait = average_wait(LONG_RUN_CUSTOMERS, seed, ServerType.DRIVE_IN)
        assert drive_in_wait <= baseline_wait, (
            f"Seed {seed}: DRIVE_IN wait ({drive_in_wait:.4f}) "
            f"> baseline ({baseline_wait:.4f})"
        )


def run_short_scenarios(verbose=False):
    """Run baseline and all extra-server variations on a short seed and verify invariants."""
    sim = BankSimulation(SHORT_RUN_CUSTOMERS, SHORT_RUN_SEED)
    baseline_customers = sim.run(extra_server_type=None)
    if verbose:
        print_simulation_table(sim, None)
    check_basic_invariants(sim)
    check_arrival_chain(baseline_customers)
    check_idle_time_identity(sim)
    check_stream_regression(baseline_customers)

    for server_type in ServerType:
        scenario_customers = sim.run(extra_server_type=server_type)
        if verbose:
            print_simulation_table(sim, server_type)
        check_basic_invariants(sim)
        check_arrival_chain(scenario_customers)
        check_idle_time_identity(sim)
        check_same_customers(baseline_customers, scenario_customers)


def run_long_routing_checks():
    """Verify drive-in overflow routing over long runs for baseline and all configurations."""
    sim = BankSimulation(LONG_RUN_CUSTOMERS, SHORT_RUN_SEED)
    for server_type in [None, *ServerType]:
        customers = sim.run(extra_server_type=server_type)
        check_basic_invariants(sim)
        check_arrival_chain(customers)
        check_idle_time_identity(sim)
        check_routing_rule(customers, require_overflow=(server_type is None))


def main(verbose=False):
    """Execute all simulation verification suites."""
    run_short_scenarios(verbose=verbose)
    run_long_routing_checks()
    check_no_scenario_worse_than_baseline()
    print("all checks passed")


if __name__ == "__main__":
    main(verbose=False)
