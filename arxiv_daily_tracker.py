import requests
import xml.etree.ElementTree as ET
import sqlite3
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
        author_list_str = ', '.join(author_list)

        dict_each = {'title': title_join,
                'published': published.text,
                'paper_id': paper_id_str,
                'author': author_list_str}
        paper_details.append(dict_each)
    return paper_details

def init_db():
    con = sqlite3.connect('papers.db')
    cur = con.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS papers(
            id      TEXT    PRIMARY KEY,
            title   TEXT,
            date    TEXT,
            author  TEXT
        )
        ''')
    return con

def save_papers(con, papers):
    cur = con.cursor()    
    new_papers = []
    for paper in papers:
        cur.execute('INSERT or IGNORE INTO papers VALUES(:paper_id, :title, :published, :author)', paper)
        if cur.rowcount == 1:
            new_papers.append(paper)    
    con.commit()
    return new_papers


def main():
    response = fetch_papers()
    #print(response.text)

    paper_details = parse_papers(response.text)
    #print(paper_details)
    for paper in paper_details:
        print(paper['title'], paper['published'][0:10])
        print(paper['paper_id'])

    con = init_db()
    new_papers = save_papers(con, paper_details)
    #print(new_papers)
    print(f'新论文有{len(new_papers)}篇')


if __name__ == '__main__':
    main()

