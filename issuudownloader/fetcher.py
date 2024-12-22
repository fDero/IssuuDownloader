from bs4 import BeautifulSoup
from .utils import *
from .request import *


class IssuuFetcher:
    def __init__(self, logging_callback=None):
        if logging_callback is None:
            logging_callback = print
        self._log = logging_callback

    def _fetch_html_web_page(self, url):
        response = get_request(url, headers=scrape_headers())
        if response.status_code < 200 or response.status_code >= 400:
            self._log(f"Fetched from {url} failed")
            self._log(f"Status code: {response.status_code}")
            self._log(f"Defaulting to empty html")
            return "<html></html>"
        else:
            self._log(f"Successfully fetched from {url}")
            return response.content

    def _filter_elements_by_class(self, web_page, css_selector):
        soup = BeautifulSoup(web_page, features='html.parser')
        elements = soup.select(css_selector)
        self._log(f"Filtered {len(elements)} elements with css-selector {css_selector}")
        return elements

    def _extract_contents(self, elements):
        contents = {}
        for elem in elements:
            full_document_url = 'https://issuu.com' + elem.get('href')
            document_id = self.fetch_document_id(full_document_url)
            full_document_name = f"{elem.text} ({document_id})"
            contents[full_document_name] = full_document_url
        self._log(f"Extracted {len(contents)} elements from {len(elements)} elements")
        return contents

    def fetch_document_id(self, document_url):
        issuu_oembed_url = f"https://issuu.com/oembed?url={document_url}&format=json"
        self._log(f"Searching for oembed: {issuu_oembed_url}")
        response = get_request(issuu_oembed_url, headers=download_headers(), stream=True)
        template = json.loads(response.content)['thumbnail_url']
        prefix = "https://image.isu.pub/"
        suffix = "/jpg/page_1_thumb_medium.jpg"
        assert template.startswith(prefix)
        assert template.endswith(suffix)
        document_id = template[len(prefix):-len(suffix)]
        self._log(f"Document with url: {document_url} has been given ID: {document_id}")
        return document_id

    def fetch_filter_and_extract_contents_from_issuu_page(self, issuu_page_url):
        web_page = self._fetch_html_web_page(issuu_page_url)
        publication_class_css_selector = 'a[class*="PublicationCard__publication-card__card-link__hUKEG__0-0-"]'
        filtered_elements = self._filter_elements_by_class(web_page, publication_class_css_selector)
        contents = self._extract_contents(filtered_elements)
        self._log("operation 'fetch_filter_and_extract_contents_from_issuu_page' completed")
        return contents

    def fetch_filter_and_extract_pagination_data_from_issuu_page(self, issuu_page_url):
        pagination_class_css_selector = 'ul[class*="Pagination__pagination__inner__iHwTs__0-0-"]'
        web_page = self._fetch_html_web_page(issuu_page_url)
        elements = self._filter_elements_by_class(web_page, pagination_class_css_selector)
        self._log("operation 'fetch_filter_and_extract_pagination_data_from_issuu_page' completed")
        return elements