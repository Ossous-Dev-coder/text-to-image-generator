import time
import statistics
import psutil

def generate():
    time.sleep(1)

def measure(func, iterations):

    execution_times = []

    func()
    for i in range(iterations):
        start = time.perf_counter()
        func()
        end = time.perf_counter()
        execution_times.append(end-start)

    return {
        "average execution time": statistics.mean(execution_times),
        "median execution time": statistics.median(execution_times),
        "minimum execution time": min(execution_times),
        "maximum execution time": max(execution_times)
    }

def get_memory_usage():

    occupied_memory = psutil.Process().memory_info().rss / (1024 ** 2)
    return occupied_memory




results = measure(generate, 5)
memory_usage = get_memory_usage()

print(results)
print("memory:", memory_usage)