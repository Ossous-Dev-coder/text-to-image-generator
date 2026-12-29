import time
import statistics
import psutil
import threading

def generate():
    time.sleep(1)

def measure(generate, iterations, memory_monitor):

    execution_times = []
    
    generate()
    memory_samples = [get_memory_usage()]
    thread_event = threading.Event()
    thread = threading.Thread(target=memory_monitor, args=(thread_event, memory_samples))
    thread.start()
    try:
        cpu_start = time.process_time()
        for i in range(iterations):
            start = time.perf_counter()
            generate()
            end = time.perf_counter()
            execution_times.append(end-start)
        cpu_elapsed_time = time.process_time() - cpu_start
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
    }

def get_memory_usage():

    occupied_memory = psutil.Process().memory_info().rss / (1024 ** 2)
    return occupied_memory

def memory_monitor(stop_event, memory_samples):
    while not stop_event.is_set():
        memory_samples.append(get_memory_usage())
        stop_event.wait(0.05)


results = measure(generate, 5, memory_monitor)

print(results)

