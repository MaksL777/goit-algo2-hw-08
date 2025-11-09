import time  
import random
from collections import OrderedDict

# LRU Cache
class LRUCache:

    def __init__(self, capacity: int):
        self.cache = OrderedDict()  
        self.capacity = capacity

    def get(self, key):
        if key not in self.cache: 
            return -1
        self.cache.move_to_end(key) 
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)                 

# Базові операції  
def range_sum_no_cache(array, left, right):
    return sum(array[left:right + 1])


def update_no_cache(array, index, value):
    array[index] = value

# З кешем 
def range_sum_with_cache(array, left, right, cache):

    key = (left, right)
    res = cache.get(key)
    if res != -1: 
        return res 
    res = sum(array[left:right + 1]) 
    cache.put(key, res)
    return res

  
def update_with_cache(array, index, value, cache):

    array[index] = value 
    keys_to_delete = [key for key in cache.cache if key[0] <= index <= key[1]]  
    for k in keys_to_delete:
        del cache.cache[k]

# Генерація запитів  
def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):

    hot = [(random.randint(0, n // 2), random.randint(n // 2, n - 1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:  
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else: 
            if random.random() < p_hot:  
                left, right = random.choice(hot)
            else: 
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


# Тестування
def run_without_cache(array, queries):
    for q in queries:
        if q[0] == "Range":
            range_sum_no_cache(array, q[1], q[2])
        elif q[0] == "Update":
            update_no_cache(array, q[1], q[2])


def run_with_cache(array, queries, capacity=1000):
    cache = LRUCache(capacity)
    for q in queries:
        if q[0] == "Range":
            range_sum_with_cache(array, q[1], q[2], cache)
        elif q[0] == "Update":
            update_with_cache(array, q[1], q[2], cache)


# Головна програма  
def main():

    n = 100_000
    q = 50_000
    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    print("Запускаємо тест без кешу ...")
    start = time.time()
    run_without_cache(array[:], queries)
    no_cache_time = time.time() - start
    print(f"Без кешу: {no_cache_time:.2f} c")
 
    print("\nЗапускаємо тест із LRU-кешем ...")
    start = time.time()
    run_with_cache(array[:], queries)
    cache_time = time.time() - start
    print(f"LRU-кеш: {cache_time:.2f} c  (прискорення ×{no_cache_time/cache_time:.2f})")


if __name__ == "__main__":
    main()
