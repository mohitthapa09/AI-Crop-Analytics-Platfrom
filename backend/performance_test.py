import time

def test_performance():
    start_time = time.perf_counter()

    # Example operation
    total = 0
    for i in range(1000000):
        total += i

    end_time = time.perf_counter()

    execution_time = end_time - start_time

    print("Operation completed.")
    print("Execution Time:", execution_time, "seconds")
    print("Execution Time:", execution_time * 1000, "milliseconds")


test_performance()