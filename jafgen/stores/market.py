# jafgen/stores/market.py

import random # <-- ADD THIS IMPORT
from typing import Iterator

import numpy as np
from faker import Faker

from jafgen.customers.customers import (
    BrunchCrowd,
    Casuals,
    Commuter,
    Customer,
    HealthNut,
    RemoteWorker,
    Student,
)
from jafgen.customers.order import Order
from jafgen.customers.tweet import Tweet
from jafgen.stores.store import Store
from jafgen.time import Day

fake = Faker()

class Market:
    PersonaMix = [
        (Commuter, 0.25),
        (RemoteWorker, 0.25),
        (BrunchCrowd, 0.1),
        (Student, 0.2),
        (Casuals, 0.1),
        (HealthNut, 0.1),
    ]

    def __init__(self, store: Store, num_customers: int, days_to_penetration: int = 365):
        self.store = store
        self.num_customers = num_customers
        self.days_to_penetration = days_to_penetration

        # --- THIS IS THE FIX (PART 1) ---
        # We no longer pre-generate a finite pool of customers.
        # self.addressable_customers: list[Customer] = [] # <-- REMOVED
        self.active_customers: list[Customer] = []

        # The large for-loop that populated addressable_customers is now gone.
        # This makes the simulation start up much faster and use less initial memory.
        # --- END FIX ---

    # --- THIS IS THE FIX (PART 2) ---
    # Add a new helper method to generate one customer on demand.
    def _generate_new_customer(self) -> Customer:
        """
        Generates a new customer by randomly selecting a persona based on the PersonaMix weights.
        """
        # The random.choices function is perfect for a weighted random selection.
        # It returns a list, so we take the first element.
        persona_class = random.choices(
            [persona[0] for persona in self.PersonaMix],
            weights=[persona[1] for persona in self.PersonaMix],
            k=1
        )[0]
        
        return persona_class(self.store)
    # --- END FIX ---

    def sim_day(self, day: Day) -> Iterator[tuple[Order | None, Tweet | None]]:
        days_since_open = self.store.days_since_open(day)
        if days_since_open < 0:
            yield None, None
            return
        elif days_since_open < 7:
            pct_penetration = min(days_since_open / self.days_to_penetration, 1)
            market_penetration = min(np.log(1.2 + pct_penetration * (np.e - 1.2)), 1)
        else:
            pct_penetration = min(days_since_open / self.days_to_penetration, 1)
            market_penetration = min(np.log(1 + pct_penetration * (np.e - 1)), 1)

        # The logic for calculating how many customers to add remains the same.
        # However, `self.num_customers` now represents the *total potential market size*
        # that the penetration curve aims for, not a hard limit.
        num_desired_customers = market_penetration * self.num_customers
        customers_to_add = int(num_desired_customers - len(self.active_customers))

        # --- THIS IS THE FIX (PART 3) ---
        for _ in range(customers_to_add):
            # Instead of popping from a finite list, we generate a new one.
            customer = self._generate_new_customer() # <-- MODIFIED
            self.active_customers.append(customer)
        # --- END FIX ---

        for customer in self.active_customers:
            order, tweet = customer.sim_day(day)
            yield order, tweet

    def plan_day(self, day: Day) -> dict[int, list[tuple[Order, Tweet | None]]]:
        """
        This method remains unchanged and will now work with the modified sim_day.
        """
        daily_schedule: dict[int, list[tuple[Order, Tweet | None]]] = {}

        for order, tweet in self.sim_day(day):
            if order:
                order_minute = order.day.total_minutes
                if order_minute not in daily_schedule:
                    daily_schedule[order_minute] = []
                daily_schedule[order_minute].append((order, tweet))
        
        return daily_schedule