# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class BmwProjectItem(scrapy.Item):
    model = scrapy.Field()
    name = scrapy.Field()
    mileage = scrapy.Field()
    registered = scrapy.Field()
    engine = scrapy.Field() # Engine capacity, e.g. "2,993 cc" (may be absent for electric cars)
    range = scrapy.Field() # Electric range (present only for electric cars, e.g. "300 miles")
    exterior = scrapy.Field() # Exterior color, e.g. "Brooklyn Grey"
    fuel = scrapy.Field() # Fuel type, e.g. "Diesel", "ELECTRIC", "Petrol"
    transmission = scrapy.Field()
    registration = scrapy.Field() # Registration plate, e.g. "WF73OBG"
    upholstery = scrapy.Field() # Interior material/color, e.g. "Black Sensafin Upholstery"
    pass
