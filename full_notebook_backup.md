#### Ensure data file presence



import os

path = r"D:\\AI in Automation\\MODULE 3\\ibm-aie-capstone-revenue\\data\\aavail-target.xlsx"

print("Exists:", *os.path.exists(path)*)



Exists: False



#### Load customer demographic data



import pandas as pd

path = r"D:\\AI in Automation\\MODULE 3\\ibm-aie-capstone-revenue\\data\\*aavail-target.csv*"

df = pd.read\_csv(path)



print("Actual Columns:", df.columns.tolist())

print(df.head())



Actual Columns: \['customer\_id', 'is\_subscriber', 'country', 'age', 'customer\_name', 'subscriber\_type', 'num\_streams']

&nbsp;  customer\_id  is\_subscriber        country  age     customer\_name  \\

0            1              1  united\_states   21        Kasen Todd   

1            2              0      singapore   30      Ensley Garza   

2            3              0  united\_states   21     Lillian Carey   

3            4              1  united\_states   20  Beau Christensen   

4            5              1      singapore   21    Ernesto Gibson   



&nbsp;   subscriber\_type  num\_streams  

0    aavail\_premium           23  

1  aavail\_unlimited           12  

2    aavail\_premium           22  

3      aavail\_basic           19  

4    aavail\_premium           23







#### Load transactional data



import pandas as pd

import matplotlib.pyplot as plt



\# ✅ Load JSON file

path = r"D:\\AI in Automation\\MODULE 3\\ibm-aie-capstone-revenue\\data\\*test\_sample.json*"

df = pd.read\_json(path)



\# ✅ Convert 'InvoiceDate' to datetime and 'TotalPrice' to float

df\['InvoiceDate'] = pd.to\_datetime(df\['InvoiceDate'])

df\['TotalPrice'] = df\['TotalPrice'].astype(float)



\# ✅ Extract date only (without time)

df\['Date'] = df\['InvoiceDate'].dt.date



\# ✅ Aggregate revenue by day

daily\_revenue = df.groupby('Date')\['TotalPrice'].sum().reset\_index()



\# ✅ Plot

plt.figure(figsize=(10, 5))

plt.plot(daily\_revenue\['Date'], daily\_revenue\['TotalPrice'], marker='o')

plt.title("Daily Revenue Over Time")

plt.xlabel("Date")

plt.ylabel("Revenue (€)")

plt.grid(True)

plt.xticks(rotation=45)

plt.tight\_layout()

plt.show()









import pandas as pd



\# ✅ Adjust this path only if needed

csv\_path = r'D:\\AI in Automation\\MODULE 3\\ibm-aie-capstone-revenue\\data\\aavail-target.csv'



\# Load the customer dataset

customer\_df = pd.read\_csv(csv\_path)



\# Display shape and sample

print("Shape:", customer\_df.shape)

print("Columns:", customer\_df.columns.tolist())

display(customer\_df.head())



customer\_id 	is\_subscriber 	country 	age 	customer\_name 	subscriber\_type 	num\_streams

0 	1 	1 	united\_states 	21 	Kasen Todd 	aavail\_premium 	23

1 	2 	0 	singapore 	30 	Ensley Garza 	aavail\_unlimited 	12

2 	3 	0 	united\_states 	21 	Lillian Carey 	aavail\_premium 	22

3 	4 	1 	united\_states 	20 	Beau Christensen 	aavail\_basic 	19

4 	5 	1 	singapore 	21 	Ernesto Gibson 	aavail\_premium 	23







#### Simulated data generation



import pandas as pd

import numpy as np

from datetime import datetime, timedelta

import os



\# Ensure the directory exists

os.makedirs('data', exist\_ok=True)



*# Generate realistic invoice records*

np.random.seed(42)

dates = pd.date\_range(start='2023-05-01', end='2023-05-30', freq='D')

countries = \['Germany', 'France', 'United States']



data = \[]

for date in dates:

&nbsp;   for country in countries:

&nbsp;       for i in range(np.random.randint(5, 15)):  # 5 to 15 invoices/day

&nbsp;           data.append({

&nbsp;               'InvoiceID': f'INV{np.random.randint(10000, 99999)}',

&nbsp;               'CountryName': country,

&nbsp;               'InvoiceDate': date + timedelta(minutes=np.random.randint(0, 1440)),

&nbsp;               'TotalPrice': round(np.random.uniform(10, 100), 2)

&nbsp;           })



invoice\_df = pd.DataFrame(data)



\# Save as JSON

invoice\_df.to\_json('data/generated\_invoices.json', orient='records', indent=2)



print("✅ Invoice data generated successfully!")

print(f"Total rows: {len(invoice\_df)}")

print(invoice\_df.head())



Invoice data generated successfully!

Total rows: 849

&nbsp; InvoiceID CountryName         InvoiceDate  TotalPrice

0  INV25795     Germany 2023-05-01 14:20:00       26.51

1  INV86820     Germany 2023-05-01 02:01:00       24.04

2  INV47194     Germany 2023-05-01 01:27:00       40.03

3  INV70263     Germany 2023-05-01 02:10:00       11.85

4  INV10769     Germany 2023-05-01 05:43:00       84.92







import pandas as pd



\# Load the generated JSON

invoice\_df = pd.read\_json('data/generated\_invoices.json')



\# Convert date field to datetime

invoice\_df\['InvoiceDate'] = pd.to\_datetime(invoice\_df\['InvoiceDate'])



\# Extract only the date part (ignore time) for daily aggregation

invoice\_df\['InvoiceDay'] = invoice\_df\['InvoiceDate'].dt.date



\# Convert TotalPrice to float (just to be safe)

invoice\_df\['TotalPrice'] = invoice\_df\['TotalPrice'].astype(float)







\# Group by Country and Day, sum revenue

daily\_revenue = invoice\_df.groupby(\['CountryName', 'InvoiceDay'])\['TotalPrice'].sum().reset\_index()



\# Rename for clarity

daily\_revenue.columns = \['Country', 'Date', 'TotalRevenue']



print(daily\_revenue.head())







&nbsp;        Country        Date  TotalRevenue

0         France  1970-01-01      14293.86

1        Germany  1970-01-01      14829.56

2  United States  1970-01-01      16948.86







import matplotlib.pyplot as plt

import seaborn as sns



plt.figure(figsize=(12, 6))

sns.lineplot(data=daily\_revenue, x='Date', y='TotalRevenue', hue='Country')

plt.title("Daily Revenue per Country")

plt.xlabel("Date")

plt.ylabel("Revenue ($)")

plt.xticks(rotation=45)

plt.tight\_layout()

plt.grid(True)

plt.show()



-Empty plot









print("Data shape:", daily\_revenue.shape)

print(daily\_revenue.head(10))



Data shape: (3, 3)

&nbsp;        Country        Date  TotalRevenue

0         France  1970-01-01      14293.86

1        Germany  1970-01-01      14829.56

2  United States  1970-01-01      16948.86







\# Ensure InvoiceDate is parsed properly

invoice\_df\['InvoiceDate'] = pd.to\_datetime(invoice\_df\['InvoiceDate'], errors='coerce')



\# Drop rows where date parsing failed

invoice\_df = invoice\_df.dropna(subset=\['InvoiceDate'])



\# Extract just the date part

invoice\_df\['InvoiceDay'] = invoice\_df\['InvoiceDate'].dt.date



\# Group again

daily\_revenue = invoice\_df.groupby(\['CountryName', 'InvoiceDay']).agg({'TotalPrice': 'sum'}).reset\_index()

daily\_revenue.columns = \['Country', 'Date', 'TotalRevenue']











print(invoice\_df\[\['InvoiceDate', 'InvoiceDay']].head())

&nbsp;       ]        InvoiceDate  InvoiceDay

0 1970-01-01 00:28:02.950800  1970-01-01

1 1970-01-01 00:28:02.906460  1970-01-01

2 1970-01-01 00:28:02.904420  1970-01-01

3 1970-01-01 00:28:02.907000  1970-01-01

4 1970-01-01 00:28:02.919780  1970-01-01





#### Country-wise revenue visualization



import matplotlib.pyplot as plot (seaborn is build on top of the matplotlib)

*import seaborn as sns*

plt.figure(figsize=(12, 6))

sns.lineplot(data=daily\_revenue, x='Date', y='TotalRevenue', hue='Country')

plt.title("Daily Revenue per Country")

plt.grid(True)

plt.xticks(rotation=45)

plt.tight\_layout()

plt.show()



\- Again empty plot





print("Original Invoice Dates:\\n", invoice\_df\['InvoiceDate'].head())

print("\\nParsed Days:\\n", invoice\_df\['InvoiceDay'].head())

print("\\nUnique Dates:", invoice\_df\['InvoiceDay'].nunique())





Original Invoice Dates:

0   1970-01-01 00:28:02.950800

1   1970-01-01 00:28:02.906460

2   1970-01-01 00:28:02.904420

3   1970-01-01 00:28:02.907000

4   1970-01-01 00:28:02.919780

Name: InvoiceDate, dtype: datetime64\[ns]



Parsed Days:

&nbsp;0    1970-01-01

1    1970-01-01

2    1970-01-01

3    1970-01-01

4    1970-01-01

Name: InvoiceDay, dtype: object



Unique Dates: 1







from datetime import datetime, timedelta

import pandas as pd

import numpy as np



countries = \['Germany', 'France', 'United States']

start\_date = datetime(2023, 1, 1)



data = \[]

for i in range(30):  # 30 days of data

&nbsp;   for country in countries:

&nbsp;       for \_ in range(np.random.randint(5, 10)):  # multiple invoices per day

&nbsp;           invoice\_time = start\_date + timedelta(days=i, minutes=np.random.randint(0, 1440))

&nbsp;           data.append({

&nbsp;               'InvoiceID': f'INV{np.random.randint(10000, 99999)}',

&nbsp;               'CountryName': country,

&nbsp;               'InvoiceDate': invoice\_time,

&nbsp;               'TotalPrice': round(np.random.uniform(10, 100), 2)

&nbsp;           })



invoice\_df = pd.DataFrame(data)



\# Save to JSON

invoice\_df.to\_json('./data/generated\_invoices.json', orient='records', indent=2, date\_format='iso')







\# Parse and visualize

invoice\_df\['InvoiceDate'] = pd.to\_datetime(invoice\_df\['InvoiceDate'])

invoice\_df\['InvoiceDay'] = invoice\_df\['InvoiceDate'].dt.date



\# Group by date and country

daily\_revenue = invoice\_df.groupby(\['InvoiceDay', 'CountryName'])\['TotalPrice'].sum().reset\_index()

daily\_revenue.rename(columns={'InvoiceDay': 'Date', 'CountryName': 'Country', 'TotalPrice': 'TotalRevenue'}, inplace=True)



\# Plot

plt.figure(figsize=(12, 6))

sns.lineplot(data=daily\_revenue, x='Date', y='TotalRevenue', hue='Country')

plt.title("Daily Revenue per Country")

plt.grid(True)

plt.xticks(rotation=45)

plt.tight\_layout()

plt.show()



\- Worked.





#### Broader date range for analysis



import pandas as pd

import numpy as np

from datetime import datetime, timedelta

import os



\# Create a directory to store the JSON if it doesn't exist

os.makedirs("data", exist\_ok=True)



np.random.seed(42)



*# Simulate dates over the last 6 months*

start\_date = datetime(2023, 1, 1)

end\_date = datetime(2023, 6, 30)

date\_range = pd.date\_range(start\_date, end\_date, freq='D')



countries = \['Germany', 'France', 'United States']

data = \[]



for date in date\_range:

&nbsp;   for \_ in range(np.random.randint(5, 15)):  # multiple entries per day

&nbsp;       data.append({

&nbsp;           'InvoiceID': f'INV{np.random.randint(10000, 99999)}',

&nbsp;           'CountryName': np.random.choice(countries),

&nbsp;           'InvoiceDate': date + timedelta(minutes=np.random.randint(0, 1440)),

&nbsp;           'TotalPrice': round(np.random.uniform(10, 100), 2)

&nbsp;       })



invoice\_df = pd.DataFrame(data)



\# Save to JSON

invoice\_df.to\_json('data/generated\_invoices.json', orient='records', indent=2)

print("✅ Generated synthetic invoice data over multiple months.")import seaborn as sns



#### 

#### Date parsing and validation


import matplotlib.pyplot as plt



\# Reload and prepare data

invoice\_df = pd.read\_json('data/generated\_invoices.json')

invoice\_df\['InvoiceDate'] = pd.to\_datetime(invoice\_df\['InvoiceDate'])

invoice\_df\['Month'] = invoice\_df\['InvoiceDate'].dt.to\_period('M').dt.to\_timestamp()



\# Group by Month and Country

monthly\_country = invoice\_df.groupby(\['Month', 'CountryName'])\['TotalPrice'].sum().reset\_index()



\# Plot

plt.figure(figsize=(14, 6))

sns.lineplot(data=monthly\_country, x='Month', y='TotalPrice', hue='CountryName', marker='o')

plt.title("📊 Monthly Revenue per Country")

plt.xlabel("Month")

plt.ylabel("Total Revenue")

plt.grid(True)

plt.tight\_layout()

plt.show()







import seaborn as sns

import matplotlib.pyplot as plt



\# Reload and prepare data

invoice\_df = pd.read\_json('data/generated\_invoices.json')

invoice\_df\['InvoiceDate'] = pd.to\_datetime(invoice\_df\['InvoiceDate'])

invoice\_df\['Month'] = invoice\_df\['InvoiceDate'].dt.to\_period('M').dt.to\_timestamp()



\# Group by Month and Country

monthly\_country = invoice\_df.groupby(\['Month', 'CountryName'])\['TotalPrice'].sum().reset\_index()



\# Plot

plt.figure(figsize=(14, 6))

sns.lineplot(data=monthly\_country, x='Month', y='TotalPrice', hue='CountryName', marker='o')

plt.title("Monthly Revenue per Country")

plt.xlabel("Month")

plt.ylabel("Total Revenue")

plt.grid(True)

plt.tight\_layout()

plt.show()





\- limited view due to data span over one day







import pandas as pd

import numpy as np

from datetime import datetime, timedelta

import os



\# Fix random seed

np.random.seed(42)



\# Create folder

os.makedirs("data", exist\_ok=True)



\# Define countries and starting point

countries = \['Germany', 'France', 'United States']

start\_date = datetime(2023, 1, 1)



\# Generate 1000 records over 180 days

data = \[]

for \_ in range(1000):

&nbsp;   random\_days = np.random.randint(0, 180)

&nbsp;   random\_minutes = np.random.randint(0, 1440)

&nbsp;   date = start\_date + timedelta(days=random\_days, minutes=random\_minutes)



&nbsp;   data.append({

&nbsp;       'InvoiceID': f'INV{np.random.randint(10000, 99999)}',

&nbsp;       'CountryName': np.random.choice(countries),

&nbsp;       'InvoiceDate': date.strftime('%Y-%m-%d %H:%M:%S'),

&nbsp;       'TotalPrice': round(np.random.uniform(20, 120), 2)

&nbsp;   })



invoice\_df = pd.DataFrame(data)

invoice\_df.to\_json('data/generated\_invoices.json', orient='records', indent=2)



print("✅ Fixed: Invoice dates now spread over 6 months.")





Fixed: Invoice dates now spread over 6 months







df = pd.read\_json('data/generated\_invoices.json')

df\['InvoiceDate'] = pd.to\_datetime(df\['InvoiceDate'])



print("🗓️ First 5 Invoice Dates:\\n", df\['InvoiceDate'].head())

print("\\n📅 Unique Days:", df\['InvoiceDate'].dt.date.nunique())

print("📆 Unique Months:", df\['InvoiceDate'].dt.to\_period('M').nunique())





First 5 Invoice Dates:

&nbsp;0   2023-04-13 14:20:00

1   2023-03-16 01:27:00

2   2023-01-02 05:43:00

3   2023-01-21 19:44:00

4   2023-03-30 07:54:00

Name: InvoiceDate, dtype: datetime64\[ns]



📅 Unique Days: 179

📆 Unique Months: 6







\# Group by date only (not full datetime)

invoice\_df\['InvoiceDay'] = invoice\_df\['InvoiceDate'].dt.date



daily\_revenue = invoice\_df.groupby(\['InvoiceDay', 'CountryName'])\['TotalPrice'].sum().reset\_index()

daily\_revenue.columns = \['Date', 'Country', 'TotalRevenue']



\# Plot

plt.figure(figsize=(15, 6))

sns.lineplot(data=daily\_revenue, x='Date', y='TotalRevenue', hue='Country', marker='o')



plt.title("Daily Revenue Trend by Country", fontsize=16)

plt.xlabel("Date")

plt.ylabel("Total Revenue")

plt.grid(True)

plt.tight\_layout()

plt.show()





\- Worked.







\# Add month column

top\_df\['InvoiceMonth'] = top\_df\['InvoiceDate'].dt.to\_period('M').dt.to\_timestamp()



\# Group and plot

monthly\_top = (

&nbsp;   top\_df.groupby(\['InvoiceMonth', 'CountryName'])\['TotalPrice']

&nbsp;   .sum()

&nbsp;   .reset\_index()

&nbsp;   .rename(columns={'InvoiceMonth': 'Month', 'CountryName': 'Country', 'TotalPrice': 'TotalRevenue'})

)



plt.figure(figsize=(14, 6))

sns.lineplot(data=monthly\_top, x='Month', y='TotalRevenue', hue='Country', marker='o')

plt.title("Monthly Revenue Trend (Top 3 Countries)", fontsize=16)

plt.xlabel("Month")

plt.ylabel("Total Revenue")

plt.grid(True)

plt.tight\_layout()

plt.show()









