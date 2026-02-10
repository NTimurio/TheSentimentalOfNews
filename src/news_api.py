import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class Article:
    def __init__(self, title: str, description: str, url: str, published_at: str, source: str):
        self.title = title
        self.description = description
        self.url = url
        self.published_at = published_at
        self.source = source

    def __repr__(self):
        return f"Article(title='{self.title}', source='{self.source}', date='{self.published_at}')"


class NewsAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2/everything"

    def get_news(self, query: str, days: int) -> List[Article]:

        from_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        params = {
            'q': f'"{query}"',
            'from': from_date,
            'sortBy': 'publishedAt',
            'apiKey': self.api_key,
            'language': 'ru',
            'pageSize': 100
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status'] != 'ok':
                raise Exception(f"Ошибка API: {data.get('message', 'Неизвестная ошибка')}")
            
            articles_data = data.get('articles', [])
            articles = []
            
            filtered_articles = []
            query_lower = query.lower()
            
            for article_data in articles_data:
                title = article_data.get('title', '') or ''
                description = article_data.get('description', '') or ''
                
                if query_lower in title.lower() or query_lower in description.lower():
                    article = Article(
                        title=title,
                        description=description,
                        url=article_data['url'],
                        published_at=article_data['publishedAt'],
                        source=article_data['source']['name'] if article_data['source'] else ''
                    )
                    filtered_articles.append(article)
            
            return filtered_articles
            
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при выполнении запроса: {e}")
            return []
        except KeyError as e:
            print(f"Ошибка при разборе ответа API: {e}")
            return []
        except Exception as e:
            print(f"Неизвестная ошибка: {e}")
            return []


if __name__ == "__main__":
    API_KEY = "231a3eca9c5f4ec79b39ced92a2f66bd"
    news_api = NewsAPI(API_KEY)
    
    articles = news_api.get_news("Яндекс", 7)
    
    print(f"Найдено {len(articles)} новостей:")
    for article in articles[:5]:
        print(f"- {article.title} ({article.published_at})")