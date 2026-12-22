import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

conn = sqlite3.connect('Hotel.db')
DATA_DIR = os.path.abspath('../Dataset')
Bookings = pd.read_sql('select * from Bookings', conn)
Property = pd.read_csv(os.path.join(DATA_DIR,'hotel_property_info.csv'))
Channel = pd.read_csv(os.path.join(DATA_DIR,'booking_channel_info.csv'))
Rooms = pd.read_csv(os.path.join(DATA_DIR,'room_type_codes.csv'))

summary_by_property = Bookings.groupby('property_code').agg(
    Revenue =('total_amount','sum'),
    Booking_count =('booking_id','count'))
summary_by_property['PROPERTY_NAME']= summary_by_property.index.map(
    Property.set_index('PROPERTY_CODE')['PROPERTY_NAME']
    )
summary_by_channel = Bookings.groupby('channel_code').agg(
    Revenue =('total_amount','sum'),
    Booking_count =('booking_id','count'))
summary_by_channel['CHANNEL_NAME'] = summary_by_channel.index.map(
    Channel.set_index('CHANNEL_CODE')['CHANNEL_NAME']
    )

summary_by_property.to_sql('summary_by_property',conn, if_exists = 'replace', index = True)
summary_by_channel.to_sql('summary_by_channel',conn, if_exists = 'replace', index = True)
print(summary_by_property)
print('\n',summary_by_channel)


Property.to_sql('Property',conn, if_exists = 'replace', index = False)
Revenue = pd.read_sql('''
select p.PROPERTY_NAME,b.property_code, sum(b.total_amount) as revenue,
count(b.booking_id) as Booking_count from bookings b join Property p
on b.property_code = p.PROPERTY_CODE group by p.PROPERTY_CODE, p.PROPERTY_NAME
''', conn)
print(Revenue)

Channel.to_sql('Channel',conn, if_exists ='replace', index = False)
Cancellation = pd.read_sql('''
select c.CHANNEL_NAME,avg(b.cancelled)* 100 as Cancellation_rate
from Bookings b join Channel c on b.channel_code = c.CHANNEL_CODE
group by c.CHANNEL_CODE, c.CHANNEL_NAME''', conn)
print(Cancellation)

Rooms.to_sql('Rooms', conn, if_exists = 'replace', index = False)
Room_revenue = pd.read_sql('''
select r.ROOM_CATEGORY, sum(b.total_amount) as Revenue from bookings b
join Rooms r on r.ROOM_TYPE_CODE = b.room_type_code group by r.Room_TYPE_CODE,
r.ROOM_CATEGORY order by Revenue desc''', conn)
print('\n',Room_revenue)

conn.execute('drop view if exists vw_revenue_by_property')
conn.execute('''create view vw_revenue_by_property as
                select p.PROPERTY_NAME,b.property_code, sum(b.total_amount) as revenue,
                count(b.booking_id) as Booking_count from bookings b join Property p
                on b.property_code = p.PROPERTY_CODE group by p.PROPERTY_CODE, p.PROPERTY_NAME
            ''' )
conn.commit()
conn.execute('drop view if exists vm_channel_performance')
conn.execute('''create view vm_channel_performance as
                select c.CHANNEL_NAME,c.CHANNEL_CODE,avg(b.cancelled)* 100 as Cancellation_rate
                from Bookings b join Channel c on b.channel_code = c.CHANNEL_CODE
                group by c.CHANNEL_CODE, c.CHANNEL_NAME
            ''')
conn.commit()

Revenue_by_property = pd.read_sql('select * from vw_revenue_by_property',conn)
print(Revenue_by_property)

channel_performance = pd.read_sql('select * from vm_channel_performance',conn)
print(channel_performance)

Room_revenue.to_sql('Room_Revenue', conn, if_exists = 'replace', index = False)
Room_revenues = pd.read_sql('select * from Room_revenue ',conn)
Room_revenues.plot(kind = 'pie',y = 'Revenue', labels = Room_revenue['ROOM_CATEGORY'],autopct='%1.1f%%')
plt.title('Top 5 Room Types ')
plt.ylabel('')
plt.tight_layout()
plt.savefig('../Graphs/5_Top5_Room_Types.png')
plt.show()
print(Room_revenues)

Cancellation.to_sql('Cancellation', conn, if_exists = 'replace', index = False)
Cancellation_rate = pd.read_sql('select * from Cancellation', conn)
Cancellation_rate.plot(kind = 'barh', x = 'CHANNEL_NAME', y = 'Cancellation_rate' )
plt.title('Cancellation Rate by Channel')
plt.xlabel('Cancellation rate (%)')
plt.tight_layout()
plt.savefig('../Graphs/5_CancellationRate_By_Channel.png')
plt.show()
print(Cancellation_rate)
