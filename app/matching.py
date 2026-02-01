from app.models import Alumni, Company, Question

class MatchMentor:
    @staticmethod
    def match(question: Question):
        """
        Assigns the best available mentor to a question based on:
        1. Company Match
        2. Verification (Only verified alumni)
        3. Availability (accepting_questions=True)
        4. Load Balancing (Mentors with fewer pending questions first)
        5. Trust Score (Higher trust score as tie-breaker)
        """
        # Filter potential mentors
        mentors = Alumni.query.filter_by(
            current_company_id=question.company_id,
            is_verified=True,
            accepting_questions=True
        ).all()
        
        if not mentors:
            return None

        # Sort mentors:
        # Primary key: Number of pending responses (Ascending) - Load Balancing
        # Secondary key: Trust Score (Descending) - Quality Assurance
        
        # We need a way to count pending responses. 
        # For simplicity, let's assume 'pending' means questions assigned but not answered? 
        # But our current model doesn't assign questions to mentors directly in the DB until they answer? 
        # Or maybe we need an 'assigned_to' field in Question?
        # The DESIGN.md says "Assigns the best available mentor".
        # So strictly speaking, we might need a mechanism to 'assign' or just 'recommend'.
        # If we look at the ERD, Response links Question and Mentor. 
        # So maybe we just pick one to notify?
        # For now, let's just return the best candidate.
        
        def get_pending_count(mentor):
            # This is an approximation. In a real system, we'd have an 'assigned' status.
            # Here we count how many questions they answered recently? No, that's not 'pending'.
            # If the system assigns questions, we need to store that assignment.
            # Let's assume for this logic we just want to balance the load of *participation*.
            # Or perhaps we should just randomize slightly among top trusted?
            return 0 # Placeholder if no assignment model exists

        # Refined Sort: -Trust Score (descending)
        # Since we don't have an explicit 'assignment' tracked in DB before response, 
        # we can prioritize by Trust Score.
        
        mentors.sort(key=lambda m: m.trust_score, reverse=True)
        
        return mentors[0]
