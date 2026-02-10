from typing import List, Dict, Tuple
from src.sentiment_analysis import SentimentResult


class RecommendationEngine:
    
    def __init__(self):
        self.buy_threshold = 0.3
        self.sell_threshold = -0.3
        
    def calculate_recommendation(self, sentiments: List[SentimentResult]) -> Dict:
        if not sentiments:
            return {
                'recommendation': 'НЕТ ДАННЫХ',
                'label': 'GRAY',
                'score': 0.0,
                'summary': {
                    'positive_count': 0,
                    'negative_count': 0,
                    'neutral_count': 0,
                    'total_count': 0
                },
                'confidence': 0.0
            }
        
        positive_count = sum(1 for s in sentiments if s.label == 'POSITIVE')
        negative_count = sum(1 for s in sentiments if s.label == 'NEGATIVE')
        neutral_count = sum(1 for s in sentiments if s.label == 'NEUTRAL')
        total_count = len(sentiments)
        
        total_score = 0.0
        weighted_score = 0.0
        
        for sentiment in sentiments:
            if sentiment.label == 'POSITIVE':
                total_score += 1.0
                weighted_score += sentiment.score
            elif sentiment.label == 'NEGATIVE':
                total_score -= 1.0
                weighted_score -= sentiment.score
            else:
                total_score += 0.0
                weighted_score += 0.0
        
        avg_score = total_score / total_count if total_count > 0 else 0.0
        weighted_avg_score = weighted_score / total_count if total_count > 0 else 0.0
        
        recommendation, color_label = self._get_recommendation_label(avg_score)
        
        confidence = min(len(sentiments) / 10.0, 1.0)
        
        return {
            'recommendation': recommendation,
            'label': color_label,
            'score': avg_score,
            'weighted_score': weighted_avg_score,
            'summary': {
                'positive_count': positive_count,
                'negative_count': negative_count,
                'neutral_count': neutral_count,
                'total_count': total_count
            },
            'confidence': confidence
        }
    
    def _get_recommendation_label(self, score: float) -> Tuple[str, str]:

        if score >= self.buy_threshold:
            return ("ПОКУПАТЬ", "GREEN")
        elif score <= self.sell_threshold:
            return ("ПРОДАВАТЬ", "RED")
        else:
            return ("ДЕРЖАТЬ", "YELLOW")
    
    def get_detailed_analysis(self, sentiments: List[SentimentResult]) -> Dict:

        if not sentiments:
            return {}
        
        analysis = {
            'overall_score': 0,
            'avg_confidence': 0,
            'most_positive': None,
            'most_negative': None,
            'trend': 'NEUTRAL'
        }
        
        total_score = 0
        total_confidence = 0
        
        positive_items = []
        negative_items = []
        
        for i, sentiment in enumerate(sentiments):
            if sentiment.label == 'POSITIVE':
                total_score += 1
                positive_items.append((i, sentiment.score))
            elif sentiment.label == 'NEGATIVE':
                total_score -= 1
                negative_items.append((i, sentiment.score))
            
            total_confidence += sentiment.score
        
        analysis['overall_score'] = total_score / len(sentiments) if sentiments else 0
        analysis['avg_confidence'] = total_confidence / len(sentiments) if sentiments else 0
        
        if positive_items:
            analysis['most_positive'] = max(positive_items, key=lambda x: x[1])
        if negative_items:
            analysis['most_negative'] = min(negative_items, key=lambda x: x[1])
        
        if analysis['overall_score'] > 0.2:
            analysis['trend'] = 'ПОЗИТИВНЫЙ'
        elif analysis['overall_score'] < -0.2:
            analysis['trend'] = 'НЕГАТИВНЫЙ'
        else:
            analysis['trend'] = 'НЕЙТРАЛЬНЫЙ'
        
        return analysis


if __name__ == "__main__":
    from src.sentiment_analysis import SentimentResult
    
    test_sentiments = [
        SentimentResult('POSITIVE', 0.9),
        SentimentResult('POSITIVE', 0.8),
        SentimentResult('NEGATIVE', 0.7),
        SentimentResult('NEUTRAL', 0.5),
        SentimentResult('POSITIVE', 0.6)
    ]
    
    engine = RecommendationEngine()
    result = engine.calculate_recommendation(test_sentiments)
    
    print("Результаты анализа:")
    print(f"Рекомендация: {result['recommendation']}")
    print(f"Цвет: {result['label']}")
    print(f"Средняя оценка: {result['score']:.2f}")
    print(f"Количество положительных: {result['summary']['positive_count']}")
    print(f"Количество отрицательных: {result['summary']['negative_count']}")
    print(f"Количество нейтральных: {result['summary']['neutral_count']}")
    print(f"Общее количество: {result['summary']['total_count']}")
    print(f"Уверенность: {result['confidence']:.2f}")
    
    detailed = engine.get_detailed_analysis(test_sentiments)
    print(f"\nДетальный анализ:")
    print(f"Общая оценка: {detailed['overall_score']:.2f}")
    print(f"Средняя уверенность: {detailed['avg_confidence']:.2f}")
    print(f"Тренд: {detailed['trend']}")