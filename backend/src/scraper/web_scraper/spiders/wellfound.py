import scrapy
from scraper.web_scraper.items import CompanyItems
from scraper.web_scraper.items import JobItems
from scrapy_playwright.page import PageMethod


class WellfoundJobsScraperSpider(scrapy.Spider):
    """
    Scrape company listings, role metadata, and job detail fields from Wellfound.

    Renders dynamic Wellfound role pages and individual job detail views via
    `scrapy-playwright`, flattens company and role attributes into single-row
    records suitable for CSV feed export, and follows pagination links.

    Attributes:
        name: Registered Scrapy spider identifier (`"wellfound_jobs_scraper"`).
        LIST_PLAYWRIGHT_META: Playwright request metadata and readiness waits for
            role listing and paginated result pages.
        DETAIL_PLAYWRIGHT_META: Playwright request metadata for individual job
            detail pages.

    Planned / Target Fields:
        - Company: name, description, employee count, company description, and
          recruiter/contact details.
        - Role & Detail: role title, contract type, compensation, experience,
          location, visa sponsorship, relocation support, role description,
          responsibilities, additional responsibilities, additional location
          details, and perks.

    Notes:
        Target filtering by location and role category is currently parameterized
        via `setFilters` and `start`, while detail extraction (`parse_job_detail`)
        and item schemas (`CompanyItems`, `JobItems`) are actively being expanded
        to cover all target fields.

    
     """
    name = "wellfound_jobs_scraper"

    
    LIST_PLAYWRIGHT_META = {
        "playwright": True,
        "playwright_page_methods": [
            PageMethod("wait_for_load_state", "domcontentloaded"),
            PageMethod(
                "wait_for_selector",
                "div.mb-6.w-full.rounded.border.border-gray-400.bg-white",
            ),
        ],
    }

    DETAIL_PLAYWRIGHT_META = {
        "playwright": True, 
        "playwright_page_methods": [
            PageMethod("wait_for_load_state", "domcontentloaded"),
        ],
    }

    @staticmethod
    def setFilters(role_category: str,role_slug: str) -> list[str]:
        return [role_category, role_slug]

    async def start(self):
        filters = self.setFilters("r","software-engineer")
        url = f"https://wellfound.com/role/{filters[0]}/{filters[1]}"
        yield scrapy.Request(url,meta=self.LIST_PLAYWRIGHT_META,errback=self.errback)

    @staticmethod
    def safe_get(items,index):
        return items[index] if 0 <= index < len(items) else None
    

    async def parse(self, response):
        #Company details
        for company in response.css("div.mb-6.w-full.rounded.border.border-gray-400.bg-white"):
            company_item = CompanyItems()
            company_item['name'] = company.css('div div div div div a h2.inline.text-md.font-semibold::text').get()
            company_item['description'] = company.css('span.text-xs.text-neutral-1000::text').get()
            company_item['employee_count'] = company.css('span.text-xs.italic.text-neutral-500::text').get()

            #Job details posted by company
            for company_active_jobs in company.css("div.mb-4.w-full.px-4 > div"):
                #Detailed job information
                job_links = company_active_jobs.css('a.mr-2.text-sm.font-semibold.text-brand-burgandy[href*="/jobs/"], a[href*="/jobs/"]')

                job_link = job_links[0] if job_links else None
                if not job_link:
                    continue

                role_raw = job_link.css("::text").get()
                if not role_raw or not role_raw.strip():
                    continue
                
                job_href = job_link.css("::attr(href)").get()

                spans = [s.strip() for s in company_active_jobs.css("span.pl-1.text-xs::text").getall() if s.strip()]
                job_item = JobItems()
                job_item['role'] = role_raw.strip()
                job_item['contract'] = company_active_jobs.css('span.whitespace-nowrap.rounded-lg::text').get()
                job_item['compensation'] = self.safe_get(spans, 0)
                job_item['location'] = self.safe_get(spans,1)
                job_item['experience'] = self.safe_get(spans,2)
                
                row_payload = {
                    "company_name": company_item["name"],
                    "description": company_item["description"],
                    "employee_count": company_item["employee_count"],
                    "role": job_item["role"],
                    "contract": job_item["contract"],
                    "compensation": job_item["compensation"],
                    "location": job_item["location"],
                    "experience" : job_item["experience"]
                }
                #Link validity sanitization
                if job_href:
                    yield {
                        **row_payload,
                        "job_url" : 'https://wellfound.com' + job_href
                    }
                else:
                    yield {
                        **row_payload,
                    }         
        next_page = response.css('a[aria-label="Next page"]::attr(href)').get()

        #Handles paginated pages
        if next_page is not None:
            next_page_url = 'https://wellfound.com' + next_page
            yield scrapy.Request(next_page_url, meta=self.LIST_PLAYWRIGHT_META,errback=self.errback)



    async def errback(self,failure):
            page = failure.request.meta["playwright_page"]
            await page.close()