import requests
import xml.etree.ElementTree as ET
import sqlite3
import time
import datetime as dt

ns = {'atom': 'http://www.w3.org/2005/Atom'}

def fetch_papers(area):
    response = requests.get(
        url = 'https://export.arxiv.org/api/query',
        params = {
            'search_query': f'all:"{area}"',
            'start': 0,
            'max_results': 10,
            'sortBy': 'submittedDate',
            'sortOrder': 'descending',
        },
        headers= {'User-Agent': 'arxiv-daily-tracker/0.1 (zcemenx@ucl.ac.uk)'},
        timeout = 30,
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

def write_digest(papers):
    today = dt.date.today()
    today_str = dt.date.isoformat(today)
    if papers:
        with open (f'digest_{today_str}.md', 'w', encoding='utf-8') as f:
            f.write(f'# {today_str}新论文\n\n')
            for new_paper in papers:
                f.write(f'{new_paper["title"]}\n\n')
                f.write(f'{new_paper["published"]}\n\n')
                f.write(f'https://arxiv.org/abs/{new_paper["paper_id"]}\n\n')
                f.write(f'{new_paper["author"]}\n\n')
        print(f'{today_str} new papers已写入文件 digest_{today_str}.md')
    else:
        print(f'{today_str} 没有新论文')
    
    return None



def main():
    try:
        response = fetch_papers("machine learning")
        #print(response.text)
    except requests.exceptions.RequestException as e:
            print('获取papers失败', e)
            return

    paper_details = parse_papers(response.text)
    #print(paper_details)
    for paper in paper_details:
        print(paper['title'], paper['published'][0:10])
        print(paper['paper_id'])

    con = init_db()
    new_papers = save_papers(con, paper_details)
    #print(new_papers)
    print(f'新论文有{len(new_papers)}篇')
    
    write_digest(new_papers)


if __name__ == '__main__':
    main()

