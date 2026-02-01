from app import db

class TrustCalculator:
    @staticmethod
    def update_trust_score(mentor, action, **kwargs):
        """
        Updates mentor trust score.
        Range: 0 to 100
        """
        score_change = 0
        if action == 'helpful_answer':
            score_change = 5
        elif action == 'interview_secured':
            score_change = 10
        elif action == 'referral_granted':
            score_change = 15
        elif action == 'unhelpful_answer':
            score_change = -3
        elif action == 'unanswered_question':
            score_change = -2
            
        new_score = mentor.trust_score + score_change
        
        # Clamp between 0 and 100
        mentor.trust_score = max(0, min(100, new_score))
        db.session.commit()
    
    @staticmethod
    def get_badge(score):
        if score >= 75:
            return 'Gold'
        elif score >= 50:
            return 'Silver'
        else:
            return 'Bronze'
