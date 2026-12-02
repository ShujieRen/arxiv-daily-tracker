# arxiv-daily-tracker
按关键词，自动抓取 arXiv 上的最新论文，存进本地数据库，并且只把之前没见过的新论文整理成一份摘要报告。

Feat 1: 从arxiv api获取数据。
使用requests.get中的params确认搜索领域，数量，filter，升降序。
使用requests.get中的timeout来设置等待服务器的最长秒数。
返回的数据为原始数据response。

Feat 2: 解析XML。
使用python标准库xml.etree.ElementTree中的fromstring把XML解析成元素树，返回根节点Element(root)，之后用.find() .findall()方法和.text属性提取数据。
.find()返回第一个匹配的子元素
.findall()返回所有匹配的子元素组成的列表，用来遍历arXiv返回的每个entry。
.text用来提取元素的文本内容。
arXiv返回的是带命名空间的Atom XML，因此要使用('atom:entry',ns)的格式来提取
用字符串切片，join(), split()等方法进行字符串清理，整理格式。

Feat 3: 存进SQLite并去重
使用python标准库sqlite3，首先初始化database：sqlite3.connect()，再创建cursor来执行操作数据, cur = con.cursor(), cur.execute()。使用SQL语句 CREATE TABLE IF NOT EXISTS papers(), 参数是column，类型，并设置一个primary key。
保存新论文：使用SQL语句，INSERT or IGNORE INTO papers VALUES(:a, :b, :c, :d)，参数为占位符，实际传参是后面的papers变量的一一对应的dict的key对应的value。
去重：通过cur.rowcount == 1来判断这一行还没被写过。返回一个new papers list。

Feat 4: 保存每日新文章到文件.md中。
使用python标准库datetime中的date类中的.today()和.isoformat()来获取每日日期并转换为str格式来用作md文件名。

