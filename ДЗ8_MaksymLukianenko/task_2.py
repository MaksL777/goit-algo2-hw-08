import random
from typing import Dict
import time
from collections import deque

class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):

        #Ініціалізація Rate Limiter.
        self.window_size = window_size
        self.max_requests = max_requests  
        self.user_requests: Dict[str, deque[float]] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        
        # Використовуємо .get() для уникнення подвійної перевірки
        timestamps = self.user_requests.get(user_id)
        if not timestamps:
            return # Немає чого чистити

        cutoff = current_time - self.window_size

        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()

        # Якщо deque порожній, видаляємо користувача
        if not timestamps:
            del self.user_requests[user_id]

    def can_send_message(self, user_id: str) -> bool:
    
        current_time = time.time()
        self._cleanup_window(user_id, current_time) 
        
        timestamps = self.user_requests.get(user_id)
        
        # Якщо користувача немає (timestamps is None), він може відправити
        if not timestamps: 
            return True
        
        # Перевірка ліміту
        return len(timestamps) < self.max_requests 

    def record_message(self, user_id: str) -> bool: 
        """
        Реєструє нове повідомлення, якщо ліміт не перевищено.
        Повертає True, якщо повідомлення записано, інакше False. 
        """
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        timestamps = self.user_requests.get(user_id)
        
        # Перевіряємо, чи є місце у вікні (провал, якщо ліміт вже досягнуто)
        if timestamps and len(timestamps) >= self.max_requests: 
            return False
        
        # "Людський" трюк: setdefault отримує deque або створює новий,
        # а потім ми просто додаємо час.
        self.user_requests.setdefault(user_id, deque()).append(current_time)
        return True
 
    def time_until_next_allowed(self, user_id: str) -> float:

        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        timestamps = self.user_requests.get(user_id)
        
        # Якщо записів немає або ліміт не досягнуто, чекати не потрібно
        if not timestamps or len(timestamps) < self.max_requests:
            return 0.0

        # Розрахунок часу очікування
        oldest_timestamp = timestamps[0]
        expiry_time = oldest_timestamp + self.window_size
        wait_time = expiry_time - current_time
        return max(0.0, wait_time)

# Демонстрація роботи
def test_rate_limiter(): 
    # Створюємо rate limiter
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    # Симулюємо потік повідомлень від користувачів 
    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11): 
        # Симулюємо різних користувачів 
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        # Отримуємо час очікування одразу після спроби запису
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")

        # Випадкова затримка
        time.sleep(random.uniform(0.1, 1.0))

    # Чекаємо, поки вікно очиститься
    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

if __name__ == "__main__":
    test_rate_limiter()