# jafgen/state_manager.py

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING # <-- ADD THIS IMPORT

# We will need these classes to initialize the state
from jafgen.stores.market import Market
from jafgen.stores.store import Store
from jafgen.time import Day, DayHoursOfOperation, WeekHoursOfOperation, time_from_total_minutes
from jafgen.customers.customers import CustomerId

if TYPE_CHECKING:
    from jafgen.customers.customers import Customer

# Define the time variables locally
T_7AM = time_from_total_minutes(60 * 7)
T_8AM = time_from_total_minutes(60 * 8)
T_3PM = time_from_total_minutes(60 * 15)
T_8PM = time_from_total_minutes(60 * 20)

class StateManager(ABC):
    """An abstract base class defining the contract for a state manager."""

    @abstractmethod
    def load_initial_state(self):
        """Generates and loads the initial 'state of the world'."""
        pass

    @abstractmethod
    def get_markets(self) -> list[Market]:
        """Returns all market objects."""
        pass

    @abstractmethod
    # Use a string "forward reference" for the type hint
    def add_customer_if_new(self, customer: "Customer"):
        """Adds a customer to the state if they don't already exist."""
        pass

# --- IMPLEMENTATION 1: IN-MEMORY ---

class InMemoryStateManager(StateManager):
    """Manages the simulation state using in-memory objects."""

    def __init__(self):
        self.markets: list[Market] = []
        # Use a string "forward reference" for the type hint
        self.customers: dict[CustomerId, "Customer"] = {}
        self.scale = 100 # From the original simulation

    def load_initial_state(self):
        # ... (This method remains exactly the same)
        print("Generating initial in-memory state...")
        store_configs = [
            ("Philadelphia", 0.85, 0, 9 * self.scale, 0.06),
            ("Brooklyn", 0.95, 192, 14 * self.scale, 0.04),
            ("Chicago", 0.92, 605, 12 * self.scale, 0.0625),
            ("San Francisco", 0.87, 615, 11 * self.scale, 0.075),
            ("New Orleans", 0.92, 920, 8 * self.scale, 0.04),
            ("Los Angeles", 0.87, 1107, 8 * self.scale, 0.08),
        ]
        self.markets = [
            Market(
                Store(
                    name=store_name,
                    base_popularity=popularity,
                    hours_of_operation=WeekHoursOfOperation(
                        week_days=DayHoursOfOperation(opens_at=T_7AM, closes_at=T_8PM),
                        weekends=DayHoursOfOperation(opens_at=T_8AM, closes_at=T_3PM),
                    ),
                    opened_day=Day(opened_date),
                    tax_rate=tax,
                ),
                num_customers=market_size,
            )
            for store_name, popularity, opened_date, market_size, tax in store_configs
        ]
        print(f"Initial state loaded: {len(self.markets)} markets.")


    def get_markets(self) -> list[Market]:
        return self.markets

    # Use a string "forward reference" for the type hint
    def add_customer_if_new(self, customer: "Customer"):
        if customer.id not in self.customers:
            self.customers[customer.id] = customer