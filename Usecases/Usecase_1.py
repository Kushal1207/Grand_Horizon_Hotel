import os 
import pandas as pd
import numpy as np
import sqlite3


DATA_DIR = os.path.abspath('../Dataset')

Channel = pd.read_csv(os.path.join(DATA_DIR,'booking_channel_info.csv'))
Market = pd.read_csv(os.path.join(DATA_DIR , 'city_market_info.csv'))
Bookings = pd.read_csv(os.path.join(DATA_DIR , 'hotel_bookings_dataset.csv'))
Property = pd.read_csv(os.path.join(DATA_DIR,'hotel_property_info.csv'))
Loyalty = pd.read_csv(os.path.join(DATA_DIR,'loyalty_tier_info.csv'))
RoomType = pd.read_csv(os.path.join(DATA_DIR,'room_type_codes.csv'))



print('First 10 Rows Hotel Booking : \n',Bookings.head(10))
print('\nSchema of Hotel Booking : \n',Bookings.info())
print('\nData Types of Hotel Booking : \n',Bookings.dtypes)
print("\nRows and Columns of Hotel Booking :",Bookings.shape)


for col in ['booking_date', 'checkin_date', 'checkout_date']:
    Bookings[col] = pd.to_datetime(Bookings[col],format = 'mixed')

print(Bookings[['booking_date', 'checkin_date', 'checkout_date']].dtypes)


print('Missing Values in children:',Bookings['children'].isnull().sum())
print('Missing Values in room_rate:',Bookings['room_rate'].isnull().sum())
print('Missing Values in special_requests_desc:',Bookings['special_requests_desc'].isnull().sum())
print('Missing Values in rating:',Bookings['rating'].isnull().sum())


Bookings['children'] = Bookings['children'].fillna(0)
Bookings['room_rate'] = Bookings['room_rate'].fillna(Bookings['room_rate'].median())
Bookings['special_requests_desc'] = Bookings['special_requests_desc'].fillna('none')
Bookings['rating'] = Bookings['rating'].fillna(Bookings['rating'].median())

print('cleraing Missing Values in children:',Bookings['children'].isnull().sum())
print('clearing Missing Values in room_rate:',Bookings['room_rate'].isnull().sum())
print('clearing Missing Values in special_requests_desc:',Bookings['special_requests_desc'].isnull().sum())
print('clearing Missing Values in rating:',Bookings['rating'].isnull().sum())

Bookings['channel_code'] = Bookings['channel_code'].str.strip().str.upper()
Bookings['rate_plan'] = Bookings['rate_plan'].str.strip().str.upper()

Bookings['BookingDay'] = Bookings['booking_date'].dt.day_name()
Bookings['BookingHour'] = Bookings['booking_date'].dt.hour
Bookings['LengthOfStay'] = (Bookings['checkout_date'] - Bookings['checkin_date']).dt.days
Bookings['LeadTimeDays'] = (Bookings['checkin_date'] - Bookings['booking_date'].dt.normalize()).dt.days
print(Bookings.head())


for col in Bookings.columns:
    missing = np.mean(Bookings[col].isnull())*100
    print(col, round(missing, 2),'%')
for col in Bookings.columns:
    if Bookings[col].isnull().mean()>0.5:
        Bookings.drop(columns = col, inplace = True)



conn = sqlite3.connect('../Usecases/Hotel.db')

Bookings.to_sql('bookings', conn, if_exists = 'replace', index = False)
print('Data inserted Successfully')
conn.close()


print(Bookings['room_type_code'].nunique())
print(Bookings['property_code'].nunique())

print(Bookings['LeadTimeDays'].mean())

print(Bookings['cancelled'].mean())
print(Bookings['cancelled'].mean()*100)






