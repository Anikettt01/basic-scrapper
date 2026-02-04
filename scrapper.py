import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime
import re

class AdvancedInterviewScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
        self.questions_data = []
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
            # exclude keywords  
        self.exclude_patterns = [
            r'how (is|was|are) (the )?(job security|work life balance|culture|environment)',
            r'(salary|compensation|pay|ctc|package|hike)',
            r'how (many|much|long|difficult|hard|easy) (is|are|was)',
            r'(interview process|interview experience|rounds of interview)',
            r'(benefits|perks|bonus|leaves|vacation)',
            r'(office|work from home|wfh|remote|hybrid)',
            r'(joining|offer letter|notice period)',
            r'(promotion|appraisal|increment)',
            r'(team size|manager|leadership)',
            r'(dress code|working hours)',
            r'(reviews?|rating|glassdoor)',
            r'how to (prepare|apply|get)',
            r'what (is|are) the (best|good)',
            r'should i (join|accept|take)',
            r'is .* a good company',
            r'does .* (pay|give|provide|offer) (good|well|better)',
        ]
        
        # patterns to be included
        self.include_patterns = [
            # DSA & Algorithms
            r'(array|string|linked list|tree|graph|hash|stack|queue|heap)',
            r'(sort|search|binary search|dfs|bfs|dijkstra)',
            r'(dynamic programming|dp|recursion|greedy|backtracking)',
            r'(time complexity|space complexity|big o|optimize)',
            
            # Coding
            r'(implement|write (a |the )?code|write (a |the )?function|write (a |the )?program)',
            r'(find|calculate|compute|determine|check|validate)',
            r'(reverse|rotate|merge|sort|search)',
            r'(return|output|print) (the |all |a )',
            
            # System Design
            r'design (a |an |the )?(system|service|application|platform|api)',
            r'(scalable|distributed|microservices|load balanc)',
            r'(database design|schema design|architecture)',
            r'(cache|caching|redis|cdn)',
            
            # Technical concepts
            r'(explain|describe|what is|difference between|compare)',
            r'(oops?|object oriented|class|interface|inheritance|polymorphism)',
            r'(sql|nosql|database|query|join|index)',
            r'(rest|api|http|tcp|network)',
            r'(java|python|javascript|c\+\+|react|node)',
            
            # Behavioral
            r'tell me about (a time|yourself|your experience)',
            r'(describe|give (an )?example of) (a time|a situation)',
            r'(greatest|biggest) (strength|weakness|achievement|challenge)',
            r'how (did|do|would) you (handle|deal with|resolve)',
            r'(conflict|disagreement|difficult situation|failure)',
        ]
    
    def is_valid_interview_question(self, question_text):
        text_lower = question_text.lower().strip()
        if len(text_lower) < 20 or len(text_lower) > 400:
            return False
        
        for pattern in self.exclude_patterns:
            if re.search(pattern, text_lower):
                return False

        has_valid_pattern = any(re.search(pattern, text_lower) for pattern in self.include_patterns)
        
        return has_valid_pattern
    
    def categorize_question(self, question_text):
        text_lower = question_text.lower()
        
        # System Design
        if re.search(r'design (a |an |the )?(system|service|application|url|cache|database)', text_lower):
            return 'System Design'
        
        # DSA
        elif re.search(r'(array|string|tree|graph|linked list|stack|queue|heap|sort|search|dynamic programming|recursion)', text_lower):
            return 'DSA'
        
        # Database
        elif re.search(r'(database|sql|nosql|query|index|join|table|schema)', text_lower):
            return 'Database'
        
        # Behavioral/HR
        elif re.search(r'(tell me about|describe a time|your greatest|strength|weakness|conflict|challenge|team)', text_lower):
            return 'Behavioral/HR'
        
        # Coding
        elif re.search(r'(implement|write.*code|write.*function|write.*program|code to)', text_lower):
            return 'Coding'
        
        # OOP
        elif re.search(r'(oop|object oriented|class|interface|inheritance|polymorphism|encapsulation)', text_lower):
            return 'OOP'
        
        # Web Development
        elif re.search(r'(rest|api|http|react|angular|node|frontend|backend|web)', text_lower):
            return 'Web Development'
        
        # Networking
        elif re.search(r'(network|tcp|udp|ip|protocol|socket)', text_lower):
            return 'Networking'
        
        else:
            return 'Technical'
    
    def scrape_ambitionbox(self, company_name):
        print(f"\n📊 Scraping {company_name} from AmbitionBox...")
        
        company_slug = company_name.lower().replace(' ', '-').replace('.', '')
        urls = [
            f"https://www.ambitionbox.com/{company_slug}-interview-questions",
            f"https://www.ambitionbox.com/interviews/{company_slug}-interview-questions",
        ]
        
        questions = []
        for url in urls:
            try:
                response = self.session.get(url, timeout=15)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    text_elements = soup.find_all(['p', 'div', 'span', 'h3', 'h4'])
                    
                    for elem in text_elements:
                        text = elem.get_text(strip=True)
                        if 15 < len(text) < 350 and ('?' in text or 'explain' in text.lower() or 'describe' in text.lower()):
                           
                            if self.is_valid_interview_question(text):
                                question = {
                                    'company': company_name,
                                    'question': text,
                                    'link': url,
                                    'source': 'AmbitionBox',
                                    'category': self.categorize_question(text),
                                    'scraped_at': datetime.now().isoformat()
                                }
                                questions.append(question)
                    
                    if questions:
                        break
                        
            except Exception as e:
                print(f"  ⚠️ Error: {str(e)}")
                continue
        
        
        unique_questions = []
        seen = set()
        for q in questions:
            q_key = q['question'].lower().strip()
            if q_key not in seen:
                seen.add(q_key)
                unique_questions.append(q)
        
        print(f"✅ Found {len(unique_questions)} valid questions from AmbitionBox")
        return unique_questions[:30]
    
    def scrape_interviewbit(self, company_name):
        """Scrape from InterviewBit"""
        print(f"\n📊 Scraping {company_name} from InterviewBit...")
        
        company_map = {
            'Google': 'google', 'Amazon': 'amazon', 'Microsoft': 'microsoft',
            'Facebook': 'meta', 'Apple': 'apple', 'Netflix': 'netflix',
            'Adobe': 'adobe', 'Uber': 'uber', 'Goldman Sachs': 'goldman-sachs',
            'Salesforce': 'salesforce', 'Oracle': 'oracle', 'IBM': 'ibm',
            'Cisco': 'cisco', 'Intel': 'intel', 'Twitter': 'twitter',
            'LinkedIn': 'linkedin', 'Airbnb': 'airbnb', 'Walmart': 'walmart'
        }
        
        company_slug = company_map.get(company_name, company_name.lower().replace(' ', '-'))
        url = f"https://www.interviewbit.com/company-interview-questions/{company_slug}/"
        
        questions = []
        try:
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find all links and text
                all_elements = soup.find_all(['a', 'h2', 'h3', 'h4', 'p', 'div'])
                
                for elem in all_elements:
                    text = elem.get_text(strip=True)
                    href = elem.get('href', '') if elem.name == 'a' else ''
                    
                    # Pre-filter for potential questions
                    if 15 < len(text) < 250:
                        # Apply validation
                        if self.is_valid_interview_question(text):
                            question = {
                                'company': company_name,
                                'question': text,
                                'link': href if href.startswith('http') else f"https://www.interviewbit.com{href}" if href else url,
                                'source': 'InterviewBit',
                                'category': self.categorize_question(text),
                                'scraped_at': datetime.now().isoformat()
                            }
                            questions.append(question)
                    
        except Exception as e:
            print(f"  ⚠️ Error: {str(e)}")
        
        # Remove duplicates
        unique_questions = []
        seen = set()
        for q in questions:
            q_key = q['question'].lower().strip()
            if q_key not in seen:
                seen.add(q_key)
                unique_questions.append(q)
        
        print(f"✅ Found {len(unique_questions)} valid questions from InterviewBit")
        return unique_questions[:40]
    
    def scrape_geeksforgeeks(self, company_name):
        """Scrape from GeeksforGeeks - topic-wise approach"""
        print(f"\n📊 Scraping {company_name} from GeeksforGeeks...")
        
        topics = [
            'array', 'string', 'linked-list', 'tree', 'graph', 
            'dynamic-programming', 'stack', 'queue', 'heap',
            'recursion', 'backtracking', 'greedy', 'sorting',
            'searching', 'hashing', 'matrix', 'binary-search'
        ]
        
        questions = []
        for topic in topics[:12]:  # First 12 topics
            try:
                urls = [
                    f"https://www.geeksforgeeks.org/{topic}-data-structure/",
                    f"https://www.geeksforgeeks.org/{topic}/",
                ]
                
                for url in urls:
                    try:
                        response = self.session.get(url, timeout=10)
                        if response.status_code == 200:
                            soup = BeautifulSoup(response.content, 'html.parser')
                            
                            # Find article titles and links
                            articles = soup.find_all('a', href=True)
                            
                            for article in articles[:5]:  # 5 per topic
                                title = article.get_text(strip=True)
                                href = article.get('href', '')
                                
                                # Pre-filter
                                if 15 < len(title) < 200:
                                    # Validate
                                    if self.is_valid_interview_question(title):
                                        question = {
                                            'company': company_name,
                                            'question': title,
                                            'link': href if href.startswith('http') else f"https://www.geeksforgeeks.org{href}",
                                            'source': 'GeeksforGeeks',
                                            'category': self.categorize_question(title),
                                            'scraped_at': datetime.now().isoformat()
                                        }
                                        questions.append(question)
                            
                            break  # If successful, move to next topic
                    except:
                        continue
                
                time.sleep(1)  # Respectful delay
                
            except Exception as e:
                continue
        
        # Remove duplicates
        unique_questions = []
        seen = set()
        for q in questions:
            q_key = q['question'].lower().strip()
            if q_key not in seen:
                seen.add(q_key)
                unique_questions.append(q)
        
        print(f"✅ Found {len(unique_questions)} valid questions from GeeksforGeeks")
        return unique_questions[:50]
    
    def scrape_company_comprehensive(self, company_name):
        """Scrape from all 3 sources"""
        print(f"\n{'='*70}")
        print(f"🎯 COMPREHENSIVE SCRAPING: {company_name}")
        print('='*70)
        
        all_questions = []
        
        # Scrape from 3 sources
        sources = [
            ('AmbitionBox', self.scrape_ambitionbox),
            ('InterviewBit', self.scrape_interviewbit),
            ('GeeksforGeeks', self.scrape_geeksforgeeks),
        ]
        
        for source_name, scrape_func in sources:
            try:
                questions = scrape_func(company_name)
                all_questions.extend(questions)
                time.sleep(2)  # Be respectful
            except Exception as e:
                print(f"  ❌ Error in {source_name}: {str(e)}")
                continue
        
        # Final deduplication
        unique_questions = []
        seen = set()
        for q in all_questions:
            q_key = q['question'].lower().strip()
            if q_key not in seen and len(q_key) > 15:
                seen.add(q_key)
                unique_questions.append(q)
        
        print(f"\n✅ TOTAL for {company_name}: {len(unique_questions)} unique valid questions")
        return unique_questions
    
    def scrape_multiple_companies(self, companies):
        """Scrape all companies"""
        for company in companies:
            questions = self.scrape_company_comprehensive(company)
            self.questions_data.extend(questions)
            time.sleep(3)
        
        return self.questions_data
    
    def save_to_json(self, filename='interview_questions.json'):
        """Save to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.questions_data, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Saved {len(self.questions_data)} questions to {filename}")
    
    def generate_report(self):
        """Generate detailed report"""
        if not self.questions_data:
            print("No data to report")
            return
        
        companies = {}
        sources = {}
        categories = {}
        
        for q in self.questions_data:
            companies[q['company']] = companies.get(q['company'], 0) + 1
            sources[q['source']] = sources.get(q['source'], 0) + 1
            category = q.get('category', 'Unknown')
            categories[category] = categories.get(category, 0) + 1
        
        print("\n" + "="*70)
        print("📊 FINAL SCRAPING REPORT")
        print("="*70)
        print(f"✅ Total Valid Questions: {len(self.questions_data)}")
        print(f"✅ Companies Covered: {len(companies)}")
        
        print("\n📈 Questions per Company:")
        for company, count in sorted(companies.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {company:20s}: {count:3d} questions")
        
        print("\n🌐 Questions per Source:")
        for source, count in sorted(sources.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {source:20s}: {count:3d} questions")
        
        print("\n📁 Questions by Category:")
        for category, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {category:20s}: {count:3d} questions")
        
        print("="*70)


def main():
    print("Advanced Interview Questions Web Scraper v3.0")
    print("="*70)
    print("smart filtering: Only DSA, System Design, Behavioral, Coding")
    print("Excludes: Salary, culture, process questions")
    print("="*70)
    
    companies = [
        'Google', 'Amazon', 'Microsoft', 'Facebook', 'Apple',
        'Netflix', 'Adobe', 'Uber', 'Goldman Sachs', 'Salesforce',
        'Oracle', 'IBM', 'Cisco', 'Intel', 'Twitter',
        'LinkedIn', 'Airbnb', 'Walmart'
    ]
    
    print(f"\nCompanies to scrape: {len(companies)}")
    print(f"Estimated time: 8-10 minutes")
    print(f"Sources: AmbitionBox, InterviewBit, GeeksforGeeks")
    print("\n" + "="*70)
    
    input("Press Enter to start scraping...")
    
    scraper = AdvancedInterviewScraper()
    
    questions = scraper.scrape_multiple_companies(companies)
    
   
    if questions:
        scraper.save_to_json('interview_questions.json')
        scraper.generate_report()
        
        print("\n📝 Sample Questions (First 5):")
        print("-" * 70)
        for i, q in enumerate(questions[:5], 1):
            print(f"\n{i}. Company: {q['company']}")
            print(f"   Category: {q.get('category', 'N/A')}")
            print(f"   Question: {q['question'][:100]}...")
            print(f"   Source: {q['source']}")
        
        print("\nScraping completed! Check 'interview_questions.json'")
    else:
        print("\nNo valid questions scraped. Check filters or connection.")


if __name__ == "__main__":
    main()