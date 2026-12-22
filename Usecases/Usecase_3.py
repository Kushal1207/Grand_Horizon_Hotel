import os
import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt

conn = sqlite3.connect('Hotel.db')
DATA_DIR = os.path.abspath('../Dataset')
Bookings = pd.read_sql('select * from Bookings', conn)
Property = pd.read_csv(os.path.join(DATA_DIR,'hotel_property_info.csv'))

cancellation = Bookings.groupby('loyalty_tier')['cancelled'].mean()*100
cancellation.plot(kind ='bar')
plt.title('Cancellation rate by Loyalty Tire')
plt.ylabel('Cancellation Rate(%)')
plt.savefig('../Graphs/3_Cancellation_rate_by_Loyalty.png')
plt.show()
print(cancellation)

Bookings['LengthOfStay'].plot(kind = 'hist',bins = 10)
plt.title('Length of Stay ')
plt.xlabel('Nights ')
plt.savefig('../Graphs/3_Length_of_Stay.png')
plt.show()


plt.scatter(Bookings['LeadTimeDays'],Bookings['total_amount'])
plt.title('Lead Time vs Total Amount')
plt.xlabel('Lead Time(Days)')
plt.ylabel('Total Amount')
plt.savefig('../Graphs/3_TeadTime_vs_TotalAmount.png')
plt.show()

Bookings = Bookings.merge(
    Property[['PROPERTY_CODE', 'PROPERTY_NAME']],
    right_on='PROPERTY_CODE',
    left_on = 'property_code',
    how='left'
)

Rating = Bookings.groupby('PROPERTY_NAME')['rating'].mean()

Rating.plot(kind='bar')
plt.title('Average Guest Rating by Property')
plt.ylabel('Average Rating')
plt.tight_layout()
plt.savefig('../Graphs/3_GuestRating_by_Property.png')
plt.show()
print(Rating)

Q1 = np.percentile(Rating.dropna(),25)
Q3 = np.percentile(Rating.dropna(),75)
IQR = Q3-Q1

outliers = Rating[(Rating<Q1-1.5*IQR) | (Rating>Q3+1.5*IQR)]
print('Outlier properties')
print(outliers)

print(cancellation.idxmax())

print(Bookings['LeadTimeDays'].corr(Bookings['total_amount']))

print(outliers)

