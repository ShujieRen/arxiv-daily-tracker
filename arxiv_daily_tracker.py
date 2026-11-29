import requests

def fetch_papers():
    response = requests.get(
        url = 'http://export.arxiv.org/api/query',
        params = {
            'search_query': 'all:"Machine Learning"',
            'start': 0,
            'max_results': 10,
            'sortBy': 'submittedDate',
            'sortOrder': 'descending',
        },
        timeout = 10,
    )
    response.raise_for_status()
    return response
response = fetch_papers()
print(response.text)