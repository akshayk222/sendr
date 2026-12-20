# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class CompanyItems(scrapy.Item):
    name = scrapy.Field()
    description = scrapy.Field()
    employee_count = scrapy.Field()


class JobItems(scrapy.Item):
    role = scrapy.Field()
    contract = scrapy.Field()
    compensation = scrapy.Field()
    location = scrapy.Field()
    experience = scrapy.Field()
    
