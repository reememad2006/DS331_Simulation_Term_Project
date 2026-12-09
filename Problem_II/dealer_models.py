# Problem II - Car Dealer Models
# Showroom, Inventory, Order


class Showroom:
    """
    Display showroom that customers can inspect.
    Capacity is fixed at 5 cars.
    """

    def __init__(self, capacity=5, initial=4):
        self.capacity = capacity
        self.units = initial

    def available_space(self):
        return self.capacity - self.units

    def add_cars(self, amount):
        """Add cars up to capacity. Returns how many were actually added."""
        space = self.available_space()
        to_add = min(amount, space)
        self.units += to_add
        return to_add

    def remove_cars(self, amount):
        """Remove cars (for sales). Returns how many were actually removed."""
        to_remove = min(amount, self.units)
        self.units -= to_remove
        return to_remove

    def is_full(self):
        return self.units >= self.capacity

    def is_empty(self):
        return self.units == 0

    def __repr__(self):
        return f"Showroom(units={self.units}/{self.capacity})"


class Inventory:
    """
    Storage inventory.
    Capacity is fixed at 10 cars.
    """

    def __init__(self, capacity=10, initial=3):
        self.capacity = capacity
        self.units = initial

    def available_space(self):
        return self.capacity - self.units

    def add_cars(self, amount):
        """Add cars up to capacity. Returns how many were actually added."""
        space = self.available_space()
        to_add = min(amount, space)
        self.units += to_add
        return to_add

    def remove_cars(self, amount):
        """Remove cars (for sales). Returns how many were actually removed."""
        to_remove = min(amount, self.units)
        self.units -= to_remove
        return to_remove

    def is_full(self):
        return self.units >= self.capacity

    def is_empty(self):
        return self.units == 0

    def __repr__(self):
        return f"Inventory(units={self.units}/{self.capacity})"


class Order:
    """
    Represents a pending order that will arrive after a certain lead time.
    """

    def __init__(self, quantity, arrival_day):
        self.quantity = quantity
        self.arrival_day = arrival_day   # day number when the order becomes available

    def has_arrived(self, current_day):
        return current_day >= self.arrival_day

    def __repr__(self):
        return f"Order(qty={self.quantity}, arrives_day={self.arrival_day})"