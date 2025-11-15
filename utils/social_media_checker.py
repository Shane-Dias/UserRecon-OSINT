import requests
from bs4 import BeautifulSoup
import json
import time

class SocialMediaChecker:
    def __init__(self):
        self.platforms = {
            'github': {
                'url': 'https://github.com/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'twitter': {
                'url': 'https://twitter.com/{}',
                'check_type': 'status_code', 
                'valid_status': 200
            },
            'instagram': {
                'url': 'https://www.instagram.com/{}/',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'reddit': {
                'url': 'https://www.reddit.com/user/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'linkedin': {
                'url': 'https://www.linkedin.com/in/{}',
                'check_type': 'content_check',
                'content_indicators': ['profile']
            },
            'facebook': {
                'url': 'https://www.facebook.com/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'youtube': {
                'url': 'https://www.youtube.com/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'pinterest': {
                'url': 'https://www.pinterest.com/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'tumblr': {
                'url': 'https://{}.tumblr.com',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'flickr': {
                'url': 'https://www.flickr.com/people/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'telegram': {
                'url': 'https://t.me/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'keybase': {
                'url': 'https://keybase.io/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'gitlab': {
                'url': 'https://gitlab.com/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'bitbucket': {
                'url': 'https://bitbucket.org/{}',
                'check_type': 'status_code',
                'valid_status': 200
            },
            'medium': {
                'url': 'https://medium.com/@{}',
                'check_type': 'status_code',
                'valid_status': 200
            }
        }
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def check_username(self, username):
        results = {}
        
        for platform, config in self.platforms.items():
            try:
                url = config['url'].format(username)
                response = requests.get(url, headers=self.headers, timeout=10, allow_redirects=True)
                
                found = False
                bio = ""
                profile_data = {}
                
                if config['check_type'] == 'status_code':
                    found = response.status_code == config.get('valid_status', 200)
                elif config['check_type'] == 'content_check':
                    # Check for specific content indicating profile exists
                    content_lower = response.text.lower()
                    indicators = config.get('content_indicators', [])
                    found = any(indicator in content_lower for indicator in indicators)
                
                if found:
                    profile_data = self._extract_profile_info(platform, response.text, url)
                
                results[platform] = {
                    'found': found,
                    'url': url if found else '',
                    'bio': profile_data.get('bio', ''),
                    'name': profile_data.get('name', ''),
                    'location': profile_data.get('location', ''),
                    'status_code': response.status_code,
                    'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
                }
                
                # Be respectful to servers
                time.sleep(0.5)
                
            except Exception as e:
                results[platform] = {
                    'found': False,
                    'url': '',
                    'bio': '',
                    'error': str(e),
                    'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
                }
        
        return results

    def _extract_profile_info(self, platform, html, url):
        """Extract profile information from platform pages"""
        soup = BeautifulSoup(html, 'html.parser')
        profile_data = {}
        
        try:
            if platform == 'github':
                # Extract GitHub bio
                bio_elem = soup.find('div', class_='p-note')
                if bio_elem:
                    profile_data['bio'] = bio_elem.get_text(strip=True)
                
                # Extract name
                name_elem = soup.find('span', class_='p-name')
                if name_elem:
                    profile_data['name'] = name_elem.get_text(strip=True)
                    
            elif platform == 'twitter':
                # Extract Twitter bio
                bio_elem = soup.find('div', {'data-testid': 'UserDescription'})
                if bio_elem:
                    profile_data['bio'] = bio_elem.get_text(strip=True)
                    
            elif platform == 'reddit':
                # Extract Reddit karma and cake day
                karma_elems = soup.find_all('span', class_='_1jNPl3YV6c5ZJZ9JfnUzS0')
                if karma_elems:
                    profile_data['bio'] = f"Karma: {karma_elems[0].get_text()}" if karma_elems else ""
                    
        except Exception as e:
            profile_data['error'] = f"Extraction error: {str(e)}"

        print(profile_data)
        
        return profile_data

    def check_email(self, email):
        """Check email on platforms that allow email-based discovery"""
        # For email, we'll check common platforms and also use the local part as username
        local_part = email.split('@')[0]
        
        # Check with local part as username
        username_results = self.check_username(local_part)
        
        # Add email-specific checks here
        email_specific_results = {
            'gravatar': self._check_gravatar(email),
            'haveibeenpwned': {'found': False, 'url': '', 'bio': 'Check breach status separately'}
        }
        
        username_results.update(email_specific_results)
        return username_results

    def _check_gravatar(self, email):
        """Check Gravatar profile by email hash"""
        try:
            import hashlib
            email_hash = hashlib.md5(email.lower().encode()).hexdigest()
            url = f"https://www.gravatar.com/{email_hash}"
            response = requests.get(url, headers=self.headers, timeout=10)
            
            return {
                'found': response.status_code == 200,
                'url': url if response.status_code == 200 else '',
                'bio': 'Gravatar profile',
                'status_code': response.status_code
            }
        except:
            return {
                'found': False,
                'url': '',
                'bio': '',
                'error': 'Gravatar check failed'
            }