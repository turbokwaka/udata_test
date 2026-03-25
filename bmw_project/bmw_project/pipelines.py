# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html
import sqlite3

# useful for handling different item types with a single interface
from itemadapter import ItemAdapter


class BmwProjectPipeline:
    def __init__(self):
        self.conn = sqlite3.connect('bmw_cars.db')
        self.cur = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cur.execute("""
                CREATE TABLE IF NOT EXISTS cars (
                model TEXT,
                name TEXT,
                mileage TEXT,
                registered TEXT,
                engine TEXT,
                car_range TEXT,
                exterior TEXT,
                fuel TEXT,
                transmission TEXT,
                registration TEXT UNIQUE,
                upholstery TEXT
            )
        """)

    def process_item(self, item, spider):
        self.cur.execute("""
                         INSERT OR IGNORE INTO cars (model, name, mileage, registered, engine, car_range,
                                           exterior, fuel, transmission, registration, upholstery)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                         """, (
                             item.get('model'),
                             item.get('name'),
                             item.get('mileage'),
                             item.get('registered'),
                             item.get('engine'),
                             item.get('range'),
                             item.get('exterior'),
                             item.get('fuel'),
                             item.get('transmission'),
                             item.get('registration'),
                             item.get('upholstery')
                         ))

        self.conn.commit()
        return item

    def close_spider(self, spider):
        self.conn.close()
