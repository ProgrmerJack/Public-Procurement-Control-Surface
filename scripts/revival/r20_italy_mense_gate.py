import duckdb, re, unicodedata, csv, collections
K=lambda s: re.sub(r'[^A-Z]','',unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper())
con=duckdb.connect()
df=con.sql("""select try_cast("YEAR" as int) AS yr, CAE_NAME, CAE_TOWN, try_cast(NUMBER_OFFERS as int) n from read_parquet('/home/user/zdata/tedcsv/can_20*.parquet', union_by_name=true)
 where ISO_COUNTRY_CODE='IT' and (CPV like '555%' or CPV like '15%' or CPV like '553%') and try_cast("YEAR" as int) between 2017 and 2023""").df()
df=df[df.n.between(1,200)]
df['nm']=df.CAE_NAME.fillna('').str.upper()
df=df[df.nm.str.contains(r'^\s*COMUNE\s+DI\s+')]
df['com']=df.nm.str.replace(r'^\s*COMUNE\s+DI\s+','',regex=True).str.split(r'[-–(,]').str[0].map(K)
print('IT comune food/catering awards',len(df),'comuni',df.com.nunique())
sb=df[df.n==1].groupby('com').yr.apply(set).to_dict()
allc=set(df.com)
def tr(c,t): return int(any(y in sb.get(c,()) for y in range(t-3,t)))
sw=[c for c in allc if tr(c,2023)!=tr(c,2024)]
print('treated 2023',sum(tr(c,2023) for c in allc),'treated 2024',sum(tr(c,2024) for c in allc),'switchers',len(sw))
# list membership by comune-name key (drop province)
lists={}
for row in csv.DictReader(open('/home/user/zdata/it_mense/comuni_2023.csv')): lists.setdefault(K(row['comune_key']),set()).add(2023)
print('2023-list comuni that appear in TED',len(set(lists)&allc),'switchers on any list',len(set(sw)&set(lists)))
