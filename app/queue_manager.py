from collections import deque
import heapq

class QueueManager:
    def __init__(self):
        self.queues = {} # company_id -> deque (Standard)
        self.priority_queues = {} # company_id -> list (heapq - Urgent)

    def add_question(self, question):
        company_id = question.company_id
        if company_id not in self.queues:
            self.queues[company_id] = deque()
            self.priority_queues[company_id] = []

        if question.urgency == 'high':
            # Priority Queue (Min-heap based on timestamp usually, but here just priority)
            # We store (timestamp, question_id) to ensure FIFO within priority
            heapq.heappush(self.priority_queues[company_id], (question.timestamp, question.id))
        else:
            # Standard FIFO
            self.queues[company_id].append(question.id)

    def get_next_question(self, company_id):
        if company_id in self.priority_queues and self.priority_queues[company_id]:
            _, question_id = heapq.heappop(self.priority_queues[company_id])
            return question_id
        
        if company_id in self.queues and self.queues[company_id]:
            return self.queues[company_id].popleft()
            
        return None

# Global instance
queue_manager = QueueManager()
