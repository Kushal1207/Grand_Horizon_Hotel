import os
import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt

conn = sqlite3.connect('Hotel.db')
DATA_DIR = os.path.abspath('../Dataset')
Bookings = pd.read_sql('select * from Bookings', conn)
RoomType = pd.read_csv(os.path.join(DATA_DIR,'room_type_codes.csv'))

Revenue = Bookings.groupby('channel_code')['total_amount'].sum()
Revenue.plot(kind = 'bar')
plt.title('Revenue by channel')
plt.tight_layout()
plt.savefig('../Graphs/2_Revenue_by_channel.png')
plt.show()
print(Revenue)

Booking_shared = Bookings['channel_code'].value_counts()
Booking_shared.plot(kind = 'pie', autopct = '%1.1f%%')
plt.title('Bookings shared by channels')
plt.tight_layout()
plt.savefig('../Graphs/2_Booking_shared_by_channel.png')
plt.show()
print(Booking_shared)

Average_rate = Bookings.groupby(pd.to_datetime(Bookings['booking_date']))['room_rate'].mean()
Average_rate.plot()
plt.title('Average Daily Rate')
plt.ylabel('Average Room Rate')
plt.tight_layout()
plt.savefig('../Graphs/2_Average_Daily_Rate.png')
plt.show()
print(Average_rate)

Bookings['Room_Name'] = Bookings['room_type_code'].map(RoomType.set_index('ROOM_TYPE_CODE')['ROOM_CATEGORY'])
Bookings.boxplot(column='total_amount', by='Room_Name')
plt.tight_layout()
plt.savefig('../Graphs/2_Total_amount_distribution.png')
plt.show()

print(Revenue.idxmax())

print(Bookings.groupby('Room_Name')['total_amount'].median())

# Your ADR line chart is fluctuating up and down with several large spikes. It does not show a clear upward or downward trend.

