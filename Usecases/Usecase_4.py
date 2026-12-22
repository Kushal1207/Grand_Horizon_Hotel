import os
import pandas as pd
import numpy as np
import seaborn as sns
import sqlite3
import matplotlib.pyplot as plt

conn = sqlite3.connect('Hotel.db')
DATA_DIR = os.path.abspath('../Dataset')
Bookings = pd.read_sql('select * from Bookings', conn)
Property = pd.read_csv(os.path.join(DATA_DIR,'hotel_property_info.csv'))

Bookings = Bookings.merge(
    Property[['PROPERTY_CODE', 'PROPERTY_NAME']],
    right_on='PROPERTY_CODE',
    left_on = 'property_code',
    how='left'
)
Revenue = (Bookings.groupby('PROPERTY_NAME')['total_amount'].sum()).sort_values(ascending = True)

Revenue.plot(kind = 'barh')
plt.title('Revenue by Property')
plt.tight_layout()
plt.savefig('../Graphs/4_Revenue_by_Property.png')
plt.show()
print(Revenue)
print('Highest Revenue Property :',Revenue.idxmax())

Table = Bookings.pivot_table(
    index = 'PROPERTY_NAME',
    columns = 'booking_date',
    values = 'booking_id',
    aggfunc = 'count',
    fill_value = 0
    )
sns.heatmap(Table)
plt.tight_layout()
plt.savefig('../Graphs/4_pivotedbyProperty_vs_BookingDay.png')
plt.show()


columns = Bookings[['nights','adults','children','room_rate','total_amount',
                    'LeadTimeDays','rating']]
sns.clustermap(columns.corr(), annot = True, cmap = 'coolwarm')
plt.show()

Rating = Bookings.groupby('market_code')['rating'].mean()
Rating.plot(kind = 'bar')
plt.title('Average Gest Rating by Market')
plt.ylabel('Average Rating')
plt.tight_layout()
plt.savefig('../Graphs/4_GestRating_by_Market.jpg')
plt.show()
print(Rating)


print('Highest Revenue Property :',Revenue.idxmax())
print('Total Revenue :',Revenue.max())

print('Highest Rating market :',Rating.idxmax())
print('Average Rating:',Rating.max())

correlation = Bookings['room_rate'].corr(Bookings['rating'])
print('Corelation : ',correlation)
