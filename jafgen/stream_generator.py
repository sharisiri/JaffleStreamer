# jafgen/stream_generator.py

import time
import json
# The KafkaProducer import is no longer needed and has been removed.

from jafgen.state_manager import InMemoryStateManager
from jafgen.time import Day

def run_realtime_simulation():
    """
    The main continuous loop for the minute-by-minute real-time generator.
    This version prints all events directly to the standard output.
    """

    print("Starting real-time Jaffle Shop simulation...")
    state = InMemoryStateManager()
    state.load_initial_state()

    # The Kafka Producer setup has been completely removed.

    current_day_index = 0
    print("Initial state loaded. Starting event generation...")

    # --- THE MAIN SIMULATION LOOP ---
    while True:
        try:
            day_obj = Day(current_day_index)
            # Using flush=True ensures the "Planning" message appears immediately
            print(f"--- Planning simulation for day {current_day_index} ({day_obj.date.date()}) ---", flush=True)

            # 1. Generate the daily plan for all markets
            daily_schedules_by_market = {}
            for market in state.get_markets():
                daily_schedules_by_market[market.store.name] = market.plan_day(day_obj)

            # 2. Execute the plan, minute by minute
            for minute_of_day in range(1440):
                
                for market_name, schedule in daily_schedules_by_market.items():
                    # Check if any events are scheduled for this market at this minute
                    if minute_of_day in schedule:
                        events = schedule[minute_of_day]
                        for order, tweet in events:
                            # --- THIS IS THE CORE CHANGE ---
                            # Instead of sending to Kafka, we now print to the terminal.
                            
                            # Create a JSON string for the order
                            order_dict = order.to_dict()
                            order_json = json.dumps(order_dict, default=str)
                            print(f"ORDER: {order_json}")

                            # We can also print the line items if desired
                            for item in order.items:
                                item_dict = item.to_dict()
                                item_json = json.dumps(item_dict, default=str)
                                print(f"ITEM: {item_json}")

                            state.add_customer_if_new(order.customer)

                            if tweet:
                                tweet_dict = tweet.to_dict()
                                tweet_json = json.dumps(tweet_dict, default=str)
                                print(f"TWEET: {tweet_json}")
                
                # The producer.flush() call is no longer needed.

                # 3. Control the real-world speed of the simulation
                time.sleep(0.05)
                
                # Advance our simulated clock by one minute for the next iteration
                day_obj = day_obj.at_minute(minute_of_day + 1)

            # Finished a full day, advance to the next
            current_day_index += 1

        except KeyboardInterrupt:
            print("\nSimulation stopped.")
            break
        except Exception as e:
            print(f"An error occurred: {e}")
            time.sleep(5)