import json
import sqlalchemy
from sqlalchemy.orm import sessionmaker
from models import create_tables, Publisher, Book, Shop, Stock, Sale
from settings import login, password, host, port, name_db


DSN = f'postgresql://{login}:{password}@{host}:{port}/{name_db}'
engine = sqlalchemy.create_engine(DSN)

create_tables(engine)

Session = sessionmaker(bind=engine)
session = Session()
 
with open('tests_data.json', 'r') as fd:
    data = json.load(fd)
for record in data:
    model = {
        'publisher': Publisher,
        'shop': Shop,
        'book': Book,
        'stock': Stock,
        'sale': Sale,
    }[record.get('model')]
    session.add(model(id=record.get('pk'), **record.get('fields')))
session.commit()
   
publisher_input = input('Введите id или имя издателя:')

if publisher_input.isdigit():
    publisher_id = int(publisher_input)
    publishers = session.query(Publisher).filter(Publisher.id == publisher_id).all()
else:
    publishers = session.query(Publisher).filter(Publisher.name == publisher_input).all()

if not publishers:
    print('Издатель не найден')
else:
    for publisher in publishers:
        results = session.query(
            Book.title, 
            Shop.name, 
            Sale.price, 
            Sale.date_sale
        ).join(
            Stock, Stock.id_book == Book.id
        ).join(
            Sale, Sale.id_stock == Stock.id   
        ).join(
            Shop, Shop.id == Stock.id_shop
        ).filter(
            Book.id_publisher == publisher.id
        ).all() 

    for title, shop_name, price, date_sale in results:
        print(f'{title} | {shop_name} | {price} | {date_sale}')



session.close()

