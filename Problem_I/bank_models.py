"""Data classes for the bank simulation (Customer, Server, Queue), and an enum for the customer and server type.
Time is measured in minutes."""

from enum import Enum

class CustomerType(Enum):
    """Enumeration for the types of customers (account-related service, cash deposit/withdraw)."""
    ACCOUNT = 1
    CASH = 2

class ServerType(Enum):
    """Enumeration for the types of servers (drive-in teller, inside teller, customer service)."""
    DRIVE_IN = 1
    INSIDE = 2
    CUSTOMER_SERVICE = 3


class Customer:
    """Keeps track of and stores customer-related data, used in calculating performance measures."""
    def __init__(self, cust_id, rnd_cust_type, cust_type,
                 rnd_interarrival, interarrival_time, arrival_time, rnd_service_time, service_time):
        
        self.cust_id = cust_id
        self.rnd_cust_type = rnd_cust_type
        self.cust_type = cust_type
        self.rnd_interarrival = rnd_interarrival
        self.interarrival_time = interarrival_time
        self.arrival_time = arrival_time
        self.rnd_service_time = rnd_service_time
        self.service_time = service_time
        self.server_type = None
        self.server_id = None
        self.service_start_time = None
        self.service_end_time = None

    def waiting_time(self):
        """Returns the time spent waiting to start the customer's service."""
        return self.service_start_time - self.arrival_time

    def time_in_system(self):
        """Returns the total time a customer has spent since arrival and until service ends."""
        return self.service_end_time - self.arrival_time


class Server:
    """Keeps track of and stores server-related data (i.e. server type, time a server frees up, 
    total idle and busy times, etc.)
    Used in calculating performance measures.
    """
    def __init__(self, server_type, server_id):
        self.server_type = server_type
        self.server_id = server_id
        self.free_at = 0
        self.total_busy_time = 0
        self.total_idle_time = 0
        self.customers_served = 0

    def serve(self, customer):
        """Simulates the service of one customer, called for each customer. It sets the customer's server type, service start and end times,
        and the time the assigned server is freed at (free_at). Then, it updates the server's total busy time,
        and the number of customers served so far"""
        customer.server_type = self.server_type
        customer.server_id = self.server_id
        customer.service_start_time = max(customer.arrival_time, self.free_at)
        self.total_busy_time += customer.service_time
        self.free_at = customer.service_start_time + customer.service_time
        customer.service_end_time = self.free_at
        self.customers_served += 1


class Queue:
    """Keeps track of and stores queue-related data, used in calculating performance measures."""
    def __init__(self, queue_type, capacity=None):
        self.queue_type = queue_type
        self.capacity = capacity
        self.num_customers = 0
        self.max_length = 0
        self.num_customers_waited = 0

    def is_full(self, current_length):
        """Returns True if the number of waiting customers has reached capacity (in the case of drive-in queue).
        Returns False if capacity is None (None = unlimited, in the case of inside or customer service queue).
        current_length counts only customers currently waiting, not the customer being served."""
        if self.capacity is None:
            return False
        else:
            return current_length >= self.capacity


    def update_max_length(self, current_length):
        """Updates the maximum length of the queue."""
        self.max_length = max(self.max_length, current_length)

    def record_wait(self, customer):
        """Counts a customer for the queue, and counts the customer as having waited if their waiting time is > 0.
        Call this function after serve()."""
        self.num_customers += 1
        if customer.waiting_time() > 0: # only a wait time greater than 0 is counted as waiting.
            self.num_customers_waited += 1
