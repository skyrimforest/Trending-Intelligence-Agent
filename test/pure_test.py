from firecrawl import Firecrawl

app = Firecrawl(api_key="fc-7ea51d8d23e54018958ab10909c5bfdf")

# Scrape a website:
res=app.scrape('firecrawl.dev')
print(res)
