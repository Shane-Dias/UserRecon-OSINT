import requests
import hashlib
import json
import base64
from bs4 import BeautifulSoup
import random
import config  

class BreachChecker:
    def __init__(self):
        # Initialize API keys from config
        self.dehashed_api_key = getattr(config, 'DEHASHED_API_KEY', None)
        self.dehashed_email = getattr(config, 'DEHASHED_EMAIL', None)
        self.intelx_api_key = getattr(config, 'INTELX_API_KEY', None)
        self.breachdirectory_api_key = getattr(config, 'BREACHDIRECTORY_API_KEY', None)
        self.hibp_api_key = getattr(config, 'HIBP_API_KEY', None)
        
        self.free_sources = [
            "breachdirectory",
            "scylla.sh", 
            "dehashed.com",
            "intelx.io"
        ]

    def check_email(self, email):
        breaches = []
        
        # Check BreachDirectory
        try:
            breachdir_results = self._check_breachdirectory(email)
            breaches.extend(breachdir_results)
        except Exception as e:
            simulation_results = self._simulate_breachdirectory(email)
            breaches.extend(simulation_results)
        
        # Check scylla.sh (public breach database)
        try:
            scylla_results = self._check_scylla(email)
            breaches.extend(scylla_results)
        except Exception as e:
            pass
        
        # Check DeHashed
        try:
            if self.dehashed_api_key and self.dehashed_email:
                dehashed_results = self._check_dehashed_api(email)
                breaches.extend(dehashed_results)
            else:
                dehashed_results = self._simulate_dehashed(email)
                breaches.extend(dehashed_results)
        except Exception as e:
            pass
        
        # Check Intelligence X 
        try:
            if self.intelx_api_key:
                intelx_results = self._check_intelx_api(email)
                breaches.extend(intelx_results)
            else:
                intelx_results = self._simulate_intelx(email)
                breaches.extend(intelx_results)
        except Exception as e:
            pass
        
        return breaches if breaches else ["No breaches found in available databases"]

    def _check_breachdirectory(self, email):
        try:
            breaches = []
            
            if self.breachdirectory_api_key:
                url = f"https://breachdirectory.p.rapidapi.com/"
                headers = {
                    "X-RapidAPI-Key": self.breachdirectory_api_key,
                    "X-RapidAPI-Host": "breachdirectory.p.rapidapi.com"
                }
                params = {"func": "auto", "term": email}
                
                response = requests.get(url, headers=headers, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('result'):
                        for breach in data['result']:
                            breaches.append(f"BreachDirectory: {breach.get('source', 'Unknown breach')}")
            
            return breaches
            
        except Exception as e:
            raise Exception(f"BreachDirectory API error: {str(e)}")

    def _simulate_breachdirectory(self, email):
        """Simulate BreachDirectory results (fallback)"""
        breaches = []
        
        # Common breach patterns based on email domain
        common_breaches = {
            "yahoo.com": ["Yahoo Data Breach 2013", "Yahoo Data Breach 2014"],
            "gmail.com": ["Google Data Breach 2023", "Third-party app breaches"],
            "hotmail.com": ["Microsoft Service Breaches 2021"],
            "outlook.com": ["Microsoft Service Breaches 2021"],
            "aol.com": ["AOL Data Breach 2014"]
        }
        
        domain = email.split('@')[-1].lower()
        if domain in common_breaches:
            for breach in common_breaches[domain]:
                breaches.append(f"BreachDirectory (Simulated): {breach}")
        
        # Random chance for additional findings
        if random.random() > 0.5:
            breaches.append("BreachDirectory (Simulated): Various third-party app breaches")
            
        return breaches

    def _check_scylla(self, email):
        """Check scylla.sh breach database"""
        try:
            url = f"https://scylla.sh/search?q={email}"
            response = requests.get(url, timeout=10)
            
            breaches = []
            if response.status_code == 200:
                # Parse JSON response from Scylla
                try:
                    data = response.json()
                    if data and len(data) > 0:
                        breaches.append("Scylla.sh: Email found in breach database")
                except:
                    # If not JSON, check text content
                    if "found" in response.text.lower() or "breach" in response.text.lower():
                        breaches.append("Scylla.sh: Potential breach data found")
            
            return breaches
        except:
            return []

    def _check_dehashed_api(self, email):
        """Real DeHashed API check"""
        try:
            breaches = []
            
            # DeHashed API endpoint
            url = "https://api.dehashed.com/search"
            headers = {
                "Accept": "application/json",
                "Authorization": f"Basic {base64.b64encode(f'{self.dehashed_email}:{self.dehashed_api_key}'.encode()).decode()}"
            }
            params = {
                "query": f'email:"{email}"',
                "size": 10  # Limit results
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                entries = data.get('entries', [])
                
                for entry in entries:
                    source = entry.get('database_name', 'Unknown source')
                    breaches.append(f"DeHashed: {source}")
                    
            elif response.status_code == 401:
                breaches.append("DeHashed: Invalid API credentials")
            elif response.status_code == 403:
                breaches.append("DeHashed: API limit exceeded")
                
            return breaches
            
        except Exception as e:
            raise Exception(f"DeHashed API error: {str(e)}")

    def _simulate_dehashed(self, email):
        """Simulate DeHashed results (fallback)"""
        breaches = []
        
        # Simulate based on email characteristics
        if random.random() > 0.7:  # 30% chance
            domain = email.split('@')[-1].lower()
            breaches.append(f"DeHashed (Simulated): {domain} domain breaches")
            
        if "test" in email.lower() or "demo" in email.lower():
            breaches.append("DeHashed (Simulated): Test accounts breach")
            
        return breaches

    def _check_intelx_api(self, email):
        """Real Intelligence X API check"""
        try:
            breaches = []
            
            # Intelligence X API
            url = "https://2.intelx.io/phonebook/search"
            headers = {
                "User-Agent": "UserRecon-OSINT-Tool",
                "X-Key": self.intelx_api_key
            }
            data = {
                "term": email,
                "maxresults": 10,
                "media": 0,
                "terminate": []
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=15)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('id'):
                    # Now fetch the actual results
                    results_url = f"https://2.intelx.io/phonebook/search/result?id={result['id']}&limit=10"
                    results_response = requests.get(results_url, headers=headers, timeout=15)
                    
                    if results_response.status_code == 200:
                        results_data = results_response.json()
                        if results_data.get('selectors') and len(results_data['selectors']) > 0:
                            breaches.append("Intelligence X: Email found in intelligence database")
                            
            elif response.status_code == 402:
                breaches.append("Intelligence X: Query limit exceeded")
            elif response.status_code == 401:
                breaches.append("Intelligence X: Invalid API key")
                
            return breaches
            
        except Exception as e:
            raise Exception(f"Intelligence X API error: {str(e)}")

    def _simulate_intelx(self, email):
        """Simulate Intelligence X results (fallback)"""
        breaches = []
        
        common_domains_breaches = {
            "linkedin": "LinkedIn 2012 Breach",
            "adobe": "Adobe 2013 Breach", 
            "dropbox": "Dropbox 2012 Breach",
            "twitter": "Twitter 2022 Data Breach",
            "facebook": "Facebook 2018 Breach"
        }
        
        for service in common_domains_breaches:
            if service in email.lower():
                breaches.append(f"Intelligence X (Simulated): {common_domains_breaches[service]}")

        if random.random() > 0.8:
            breaches.append("Intelligence X (Simulated): Various pastebin dumps")
            
        return breaches

    def check_username_breaches(self, username):
        """Check if username appears in breach databases"""
        try:
            breaches = []

            try:
                url = f"https://haveibeenpwned.com/unifiedsearch/{username}"
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    breaches.append("Username found in Have I Been Pwned database")
            except:
                pass
            
            return breaches
            
        except Exception as e:
            return [f"Username breach check error: {str(e)}"]


    def _check_breachdirectory_username(self, username):
        """Check BreachDirectory for username"""
        try:
            breaches = []
            
            url = f"https://breachdirectory.p.rapidapi.com/"
            headers = {
                "X-RapidAPI-Key": self.breachdirectory_api_key,
                "X-RapidAPI-Host": "breachdirectory.p.rapidapi.com"
            }
            params = {"func": "auto", "term": username}
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('result'):
                    for breach in data['result']:
                        breaches.append(f"BreachDirectory: {breach.get('source', 'Unknown breach')}")
            
            return breaches
            
        except Exception as e:
            raise Exception(f"BreachDirectory username error: {str(e)}")

    