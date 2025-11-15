import requests
import whois
from bs4 import BeautifulSoup
import dns.resolver

class DomainChecker:
    def __init__(self):
        pass

    def check_domain_from_email(self, email):
        """Extract domain from email and perform OSINT"""
        domain = email.split('@')[-1]
        results = {}
        
        try:
            # WHOIS lookup
            results['whois'] = self._whois_lookup(domain)
            
            # DNS records
            results['dns'] = self._dns_lookup(domain)
            
            # Website metadata
            results['website'] = self._website_analysis(domain)
            
        except Exception as e:
            results['error'] = str(e)
            
        return results

    def _whois_lookup(self, domain):
        """Perform WHOIS lookup"""
        try:
            domain_info = whois.whois(domain)
            return {
                'registrar': domain_info.registrar,
                'creation_date': str(domain_info.creation_date),
                'expiration_date': str(domain_info.expiration_date),
                'name_servers': domain_info.name_servers
            }
        except:
            return {'error': 'WHOIS lookup failed'}

    def _dns_lookup(self, domain):
        """Perform basic DNS lookup"""
        try:
            dns_results = {}
            
            # A records
            try:
                a_records = dns.resolver.resolve(domain, 'A')
                dns_results['a_records'] = [str(ip) for ip in a_records]
            except:
                dns_results['a_records'] = []
                
            # MX records
            try:
                mx_records = dns.resolver.resolve(domain, 'MX')
                dns_results['mx_records'] = [str(mx) for mx in mx_records]
            except:
                dns_results['mx_records'] = []
                
            return dns_results
        except:
            return {'error': 'DNS lookup failed'}

    def _website_analysis(self, domain):
        """Analyze website metadata"""
        try:
            url = f"https://{domain}"
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            metadata = {
                'title': soup.title.string if soup.title else 'No title',
                'description': '',
                'keywords': ''
            }
            
            # Extract meta description
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc:
                metadata['description'] = meta_desc.get('content', '')
                
            # Extract meta keywords
            meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
            if meta_keywords:
                metadata['keywords'] = meta_keywords.get('content', '')
                
            return metadata
        except:
            return {'error': 'Website analysis failed'}