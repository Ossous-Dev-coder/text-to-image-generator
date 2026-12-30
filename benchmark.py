import time
import statistics
import psutil
import threading

def generate():
    time.sleep(1)

def get_memory_usage():

    occupied_memory = psutil.Process().memory_info().rss / (1024 ** 2)
    return occupied_memory

def memory_monitor(stop_event, memory_samples):
    while not stop_event.is_set():
        memory_samples.append(get_memory_usage())
        stop_event.wait(0.05)

def get_cpu_usage(total_elapsed_time, cpu_elapsed_time):

    cpu_count = psutil.cpu_count()
    total_cpus_time = cpu_count * total_elapsed_time

    return (cpu_elapsed_time / total_cpus_time) * 100

def get_execution_times(method, iterations):

    execution_times = []
    for i in range(iterations):
        time_per_iteration_start = time.perf_counter()
        method()
        iteration_time = time.perf_counter() - time_per_iteration_start
        execution_times.append(iteration_time)

    return execution_times

def measure(generate, iterations, memory_monitor):

    # Warm up
    generate()

    memory_samples = [get_memory_usage()]
    thread_event = threading.Event()
    thread = threading.Thread(target=memory_monitor, args=(thread_event, memory_samples))
    thread.start()

    try:
        cpu_time_start = time.process_time()
        total_time_start = time.perf_counter()

        execution_times = get_execution_times(generate, iterations)

        total_elapsed_time = time.perf_counter() - total_time_start
        cpu_elapsed_time = time.process_time() - cpu_time_start

    finally:
        thread_event.set()
        thread.join()


    return {
        "minimum execution time": min(execution_times),
        "average execution time": statistics.mean(execution_times),
        "median execution time": statistics.median(execution_times),
        "maximum execution time": max(execution_times),
        "peak_memory_mib": max(memory_samples),
        "cpu_time_seconds": cpu_elapsed_time,
        "cpu_usage_percent": get_cpu_usage(total_elapsed_time, cpu_elapsed_time)
    }

results = measure(generate, 5, memory_monitor)

print(results)

