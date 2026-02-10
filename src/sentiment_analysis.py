from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
from typing import List, Dict, Union
import numpy as np


class SentimentResult:
    def __init__(self, label: str, score: float):
        self.label = label
        self.score = score
    
    def __repr__(self):
        return f"SentimentResult(label='{self.label}', score={self.score})"


class SentimentAnalyzer:
    def __init__(self, model_name: str = "nlptown/bert-base-multilingual-uncased-sentiment"):
        try:
            self.model_name = model_name
            self.classifier = pipeline(
                "sentiment-analysis",
                model=model_name,
                tokenizer=model_name
            )
        except Exception as e:
            print(f"Ошибка при загрузке модели {model_name}: {e}")
            print("Попробуйте другую модель или проверьте подключение к интернету")
            raise

    def analyze(self, text: str) -> SentimentResult:
        
        if not text.strip():
            return SentimentResult("NEUTRAL", 0.5)
        
        try:
            max_length = 512
            if len(text) > max_length:
                text = text[:max_length]
            
            result = self.classifier(text)[0]
            
            label = result['label'].upper()
            score = result['score']
            
            if 'POS' in label or '4' in label or '5' in label:
                label = 'POSITIVE'
            elif 'NEG' in label or '1' in label or '2' in label:
                label = 'NEGATIVE'
            else:
                if score < 0.6:
                    label = 'NEUTRAL'
                elif 'POS' in label:
                    label = 'POSITIVE'
                elif 'NEG' in label:
                    label = 'NEGATIVE'
                else:
                    label = 'NEUTRAL'
            
            return SentimentResult(label, score)
            
        except Exception as e:
            print(f"Ошибка при анализе текста: {e}")
            return SentimentResult("NEUTRAL", 0.5)

    def analyze_batch(self, texts: List[str]) -> List[SentimentResult]:
        results = []
        
        for text in texts:
            result = self.analyze(text)
            results.append(result)
        
        return results

    def get_sentiment_label(self, score: float) -> str:

        if score > 0.1:
            return "POSITIVE"
        elif score < -0.1:
            return "NEGATIVE"
        else:
            return "NEUTRAL"


class RussianSentimentAnalyzer(SentimentAnalyzer):

    def __init__(self):
        super().__init__("blanchefort/rubert-base-cased-sentiment")



if __name__ == "__main__":
    analyzer = SentimentAnalyzer()
    
    test_texts = [
        "Яндекс запускает новый сервис, который поможет пользователям.",
        "Компания потеряла значительную часть рынка из-за плохого управления.",
        "Яндекс объявил о финансовых результатах."
    ]
    
    print("Анализ тональности:")
    for text in test_texts:
        result = analyzer.analyze(text)
        print(f"Текст: {text}")
        print(f"Результат: {result}\n")
    
    batch_results = analyzer.analyze_batch(test_texts)
    print("Пакетный анализ:")
    for i, result in enumerate(batch_results):
        print(f"{i+1}. {result}")