import requests
import xml.etree.ElementTree as ET
ns = {'atom': 'http://www.w3.org/2005/Atom'}

def fetch_papers():
    response = requests.get(
        url = 'https://export.arxiv.org/api/query',
        params = {
            'search_query': 'all:"Machine Learning"',
            'start': 0,
            'max_results': 10,
            'sortBy': 'submittedDate',
            'sortOrder': 'descending',
        },
        timeout = 20,
    )
    response.raise_for_status()
    return response

def parse_papers(xml_text):
    root = ET.fromstring(xml_text)
    paper_details = []
    for entry in root.findall('atom:entry', ns):
        title = entry.find('atom:title', ns)
        title_join = ' '.join(title.text.split())

        published = entry.find('atom:published', ns)
        paper_id = entry.find('atom:id', ns)
        paper_id_str= paper_id.text.split('/abs/')[1].rsplit('v',1)[0]

        author_list = []
        for name in entry.findall('atom:author', ns):
            author = name.find('atom:name', ns)
            author_list.append(author.text)
        dict_each = {'title': title_join,
                'published': published.text,
                'paper_id': paper_id_str,
                
                'author': author_list}
        paper_details.append(dict_each)
    return paper_details

def main():
    response = fetch_papers()
    #print(response.text)

    paper_details = parse_papers(response.text)
    #print(paper_details)
    for paper in paper_details:
        print(paper['title'], paper['published'][0:10])
        print(paper['paper_id'])


if __name__ == '__main__':
    main()

