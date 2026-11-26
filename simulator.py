import numpy as np
import heapq
from collections import deque
from dataclasses import dataclass

DEPARTURE = 0
ARRIVAL = 1

@dataclass
class SimulationState:
    clock: float
    event_calendar: list
    queue: deque

    available_servers: int

    num_arrived: int
    num_departed: int

    arrival_times: np.ndarray
    waiting_times: np.ndarray

def generate_interarrival_time(rng, arrival_rate):
    return rng.exponential(scale=1 / arrival_rate)


def generate_service_time(rng, service_mean, service_std):
    service_time = rng.normal(service_mean, service_std)
    while service_time < 0:
        service_time = rng.normal(service_mean, service_std)
    return service_time

def validate_parameters(
    arrival_rate,
    service_mean,
    service_std,
    num_servers,
    num_passengers,
    warmup
):
    if not np.isfinite(arrival_rate) or arrival_rate <= 0:
        raise ValueError("Arrival rate must be finite and positive.")

    if not np.isfinite(service_mean) or service_mean <= 0:
        raise ValueError("Service mean must be finite and positive.")

    if not np.isfinite(service_std) or service_std < 0:
        raise ValueError("Service standard deviation must be non-negative.")

    if not isinstance(num_servers, (int, np.integer)) or num_servers < 1:
        raise ValueError("Number of servers must be a positive integer.")

    if not isinstance(num_passengers, (int, np.integer)) or num_passengers < 1:
        raise ValueError("Number of passengers must be a positive integer.")

    if not isinstance(warmup, (int, np.integer)) or not 0 <= warmup < num_passengers:
        raise ValueError("Invalid warm-up period.")

def initialize_simulation(num_servers, num_passengers):
    return SimulationState(
        clock=0.0,
        event_calendar=[],
        queue=deque(),

        available_servers=num_servers,

        num_arrived=0,
        num_departed=0,

        arrival_times=np.zeros(num_passengers),
        waiting_times=np.zeros(num_passengers)
    )
    
def schedule_arrival(state, rng, arrival_rate):
    interarrival_time = generate_interarrival_time(
        rng, arrival_rate
    )

    arrival_time = state.clock + interarrival_time

    passenger_id = state.num_arrived

    heapq.heappush(
        state.event_calendar,
        (arrival_time, ARRIVAL, passenger_id)
    )
    
def start_service(
    state,
    passenger_id,
    rng,
    service_mean,
    service_std
):
    state.available_servers -= 1
    state.waiting_times[passenger_id] = (state.clock - state.arrival_times[passenger_id])

    service_time = generate_service_time(rng, service_mean, service_std)

    departure_time = state.clock + service_time

    heapq.heappush(
        state.event_calendar,
        (departure_time, DEPARTURE, passenger_id)
    )
    
def handle_arrival(
    state,
    passenger_id,
    rng,
    arrival_rate,
    service_mean,
    service_std,
    num_passengers
):
    state.arrival_times[passenger_id] = state.clock
    state.num_arrived += 1

    if state.available_servers > 0:
        start_service(state, passenger_id, rng,service_mean, service_std)

    else:
        state.queue.append(passenger_id)

    if state.num_arrived < num_passengers:
        schedule_arrival(state, rng, arrival_rate)

def handle_departure(
    state,
    rng,
    service_mean,
    service_std
):
    state.num_departed += 1
    state.available_servers += 1

    if state.queue:
        next_passenger = state.queue.popleft()
        start_service(state, next_passenger, rng,service_mean, service_std)


def simulate(
    arrival_rate,
    service_mean=1.0,
    service_std=0.25,
    num_servers=1,
    num_passengers=3000,
    warmup=0,
    seed=None
):
    """
    Simulate an M/G/c FIFO queue.

    Returns individual waiting times in minutes,excluding the first 'warmup' passengers.

    num_passengers includes the warm-up passengers.
    """

    # Validate parameters
    validate_parameters(
        arrival_rate, service_mean, service_std,
        num_servers, num_passengers, warmup
    )

    # Initialize simulation and schedule the first arrival
    rng = np.random.default_rng(seed)
    state = initialize_simulation(num_servers, num_passengers)
    schedule_arrival(state, rng, arrival_rate)

    # Main discrete-event loop
    while state.num_departed < num_passengers:
        state.clock, event_type, passenger_id = heapq.heappop(state.event_calendar)

        if event_type == ARRIVAL:
            handle_arrival(
                state, passenger_id, rng,
                arrival_rate, service_mean,
                service_std, num_passengers
            )

        elif event_type == DEPARTURE:
            handle_departure(state, rng, service_mean, service_std)

    return state.waiting_times[warmup:]

def run_tests():
    # Test 1: Single passenger in an empty system
    waits = simulate(
        arrival_rate=1.0,
        num_passengers=1,
        seed=42
    )

    assert len(waits) == 1
    assert waits[0] == 0

    print("Test 1 passed: Single passenger")


    # Test 2: Single server with warm-up
    waits = simulate(
        arrival_rate=0.5,
        service_mean=1.0,
        service_std=0.25,
        num_servers=1,
        num_passengers=10000,
        warmup=1000,
        seed=42
    )

    assert len(waits) == 9000
    assert np.all(waits >= 0)
    assert np.all(np.isfinite(waits))

    print("Test 2 passed: Single server with warm-up")
    print(f"Mean waiting time: {waits.mean():.4f} min")


    # Test 3: Two servers without warm-up
    waits = simulate(
        arrival_rate=4.2336441667,
        service_mean=1.0,
        service_std=0.25,
        num_servers=2,
        num_passengers=3000,
        warmup=0,
        seed=42
    )

    assert len(waits) == 3000
    assert np.all(waits >= 0)
    assert np.all(np.isfinite(waits))

    print("Test 3 passed: Two servers without warm-up")
    print(f"Mean waiting time: {waits.mean():.4f} min")

    print("\nAll tests passed.")


if __name__ == "__main__":
    run_tests()