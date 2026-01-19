import requests
import time
import random
import json
import base64
from colorama import init, Fore, Style
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

init(autoreset=True)

class TikTokQuickClaim:
    def __init__(self):
        self.driver = None
        self.config_file = "tiktok_config.json"
        self.logged_in = False
        
    def get_credentials(self):
        """CMD'den kullanıcı adı ve şifreyi al"""
        print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}TikTok Giriş Bilgileri{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
        
        config = self.load_config()
        if config.get('email') and config.get('password'):
            use_saved = input(f"{Fore.GREEN}Kayıtlı bilgileri kullan? ({config['email']}) [E/h]: {Style.RESET_ALL}").strip().lower()
            if use_saved in ['e', 'evet', 'y', 'yes', '']:
                return config['email'], config['password']
        
        email = input(f"{Fore.CYAN}Email/Telefon: {Style.RESET_ALL}").strip()
        password = input(f"{Fore.CYAN}Şifre: {Style.RESET_ALL}").strip()
        
        save = input(f"{Fore.YELLOW}Bilgileri kaydet? [E/h]: {Style.RESET_ALL}").strip().lower()
        if save in ['e', 'evet', 'y', 'yes', '']:
            config['email'] = email
            config['password'] = base64.b64encode(password.encode()).decode()
            self.save_config(config)
            print(f"{Fore.GREEN}✓ Bilgiler kaydedildi!{Style.RESET_ALL}")
        
        return email, password
    
    def load_config(self):
        """Config yükle"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                if 'password' in config:
                    config['password'] = base64.b64decode(config['password']).decode()
                return config
        except:
            return {}
    
    def save_config(self, config):
        """Config kaydet"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
    
    def setup_chrome_driver(self):
        """ChromeDriver kur - OTOMATİK"""
        try:
            print(f"{Fore.YELLOW}ChromeDriver kuruluyor...{Style.RESET_ALL}")
            
            options = webdriver.ChromeOptions()
            
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            
            # // Otomatik ChromeDriver indir ve kurar
            service = Service(ChromeDriverManager().install())
            
            self.driver = webdriver.Chrome(service=service, options=options)
            
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            print(f"{Fore.GREEN}✓ ChromeDriver hazır!{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            print(f"{Fore.RED}✗ ChromeDriver hatası: {e}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Chrome'u güncellediğinden emin ol!{Style.RESET_ALL}")
            return False
    
    def login_to_tiktok(self, email, password):
        """TikTok'a giriş yap"""
        try:
            print(f"{Fore.YELLOW}TikTok'a giriş yapılıyor...{Style.RESET_ALL}")
            
            self.driver.get("https://www.tiktok.com/login/phone-or-email/")
            time.sleep(3)
            
            print(f"{Fore.CYAN}Email yazılıyor...{Style.RESET_ALL}")
            email_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//input[@name='username']"))
            )
            email_input.clear()
            email_input.send_keys(email)
            time.sleep(1)
            
            print(f"{Fore.CYAN}Şifre yazılıyor...{Style.RESET_ALL}")
            password_input = self.driver.find_element(By.XPATH, "//input[@name='password']")
            password_input.send_keys(password)
            time.sleep(1)
            
            print(f"{Fore.CYAN}Giriş yapılıyor...{Style.RESET_ALL}")
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            print(f"{Fore.YELLOW}Giriş onayı bekleniyor...{Style.RESET_ALL}")
            time.sleep(5)
            
            if "tiktok.com" in self.driver.current_url and "login" not in self.driver.current_url:
                print(f"{Fore.GREEN}✓ TikTok'a giriş başarılı!{Style.RESET_ALL}")
                self.logged_in = True
                return True
            else:

                page_source = self.driver.page_source.lower()
                if "captcha" in page_source:
                    print(f"{Fore.YELLOW}⚠ CAPTCHA tespit edildi!{Style.RESET_ALL}")
                    return self.solve_captcha_manually()
                else:
                    print(f"{Fore.RED}✗ Giriş başarısız!{Style.RESET_ALL}")
                    return False
                    
        except Exception as e:
            print(f"{Fore.RED}✗ Giriş hatası: {str(e)[:100]}...{Style.RESET_ALL}")
            return False
    
    def solve_captcha_manually(self):
        """CAPTCHA'yı manuel çöz"""
        print(f"\n{Fore.YELLOW}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}MANUEL CAPTCHA ÇÖZÜMÜ{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}1. Chrome penceresindeki CAPTCHA'yı çözün")
        print(f"2. Giriş yapın (eğer gerekirse)")
        print(f"3. TikTok ana sayfasına ulaştığınızda buraya 'done' yazın{Style.RESET_ALL}")
        
        while True:
            user_input = input(f"\n{Fore.GREEN}CAPTCHA çözüldü mü? (done): {Style.RESET_ALL}").strip().lower()
            if user_input == 'done':

                if "tiktok.com" in self.driver.current_url:
                    print(f"{Fore.GREEN}✓ CAPTCHA çözüldü, giriş başarılı!{Style.RESET_ALL}")
                    self.logged_in = True
                    return True
                else:
                    print(f"{Fore.RED}✗ Hala giriş yapılamadı! Tekrar dene.{Style.RESET_ALL}")
            time.sleep(1)
    
    def check_username_availability(self, username):
        """Kullanıcı adının müsait olup olmadığını kontrol et"""
        try:
            print(f"{Fore.CYAN}@{username} kontrol ediliyor...{Style.RESET_ALL}")
            
            self.driver.get(f"https://www.tiktok.com/@{username}")
            time.sleep(3)
            
            page_source = self.driver.page_source.lower()
            
            unavailable_indicators = [
                "couldn't find this account",
                "this page isn't available", 
                "user not found",
                "numara bulunamadı",
                "sayfa mevcut değil",
                "page not found",
                "404",
                "this account doesn't exist",
            ]
            
            #// varsa user göstergeleri 
            available_indicators = [
                f"@{username}",
                "followers",
                "following",
                "likes",
                "videos",
                "takipçi",
                "beğeni",
            ]
            
            is_unavailable = any(indicator in page_source for indicator in unavailable_indicators)
            is_available = any(indicator in page_source for indicator in available_indicators)
            
            if is_unavailable:
                print(f"{Fore.GREEN}✓ @{username} MÜSAİT! 🎉{Style.RESET_ALL}")
                return True
            else:
                print(f"{Fore.RED}✗ @{username} ALINMIŞ!{Style.RESET_ALL}")
                return False
                
        except Exception as e:
            print(f"{Fore.RED}✗ Kontrol hatası: {e}{Style.RESET_ALL}")
            return False
    
    def claim_username(self, username):
        """Username'i claim et"""
        try:
            print(f"{Fore.YELLOW}@{username} claim ediliyor...{Style.RESET_ALL}")
            
            self.driver.get("https://www.tiktok.com/setting")
            time.sleep(4)
            

            edit_button = None
            for _ in range(3):  
                buttons = self.driver.find_elements(By.TAG_NAME, "button")
                for btn in buttons:
                    btn_text = btn.text.strip().lower()
                    if "edit" in btn_text and "profile" in btn_text:
                        edit_button = btn
                        break
                
                if edit_button:
                    break
                else:
                   
                    self.driver.execute_script("window.scrollBy(0, 300);")
                    time.sleep(1)
            
            if not edit_button:
                print(f"{Fore.RED}✗ 'Edit profile' butonu bulunamadı!{Style.RESET_ALL}")
                return False
            
            edit_button.click()
            time.sleep(3)
            
            username_input = None
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            
            for inp in inputs:
                inp_name = inp.get_attribute("name", "").lower()
                inp_id = inp.get_attribute("id", "").lower()
                inp_placeholder = inp.get_attribute("placeholder", "").lower()
                
                if "username" in inp_name or "username" in inp_id or "username" in inp_placeholder:
                    username_input = inp
                    break
            
            if not username_input:

                for inp in inputs:
                    if inp.get_attribute("type") == "text":
                        username_input = inp
                        break
            
            if not username_input:
                print(f"{Fore.RED}✗ Username inputu bulunamadı!{Style.RESET_ALL}")
                return False
            

            username_input.clear()
            time.sleep(1)
            

            username_input.send_keys(username)
            time.sleep(2)
            

            save_button = None
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            
            for btn in buttons:
                if "save" in btn.text.strip().lower():
                    save_button = btn
                    break
            
            if save_button:
                save_button.click()
            else:

                username_input.send_keys(Keys.ENTER)
            
            time.sleep(4)
            

            current_url = self.driver.current_url.lower()
            if username.lower() in current_url:
                print(f"{Fore.GREEN}{'🎉'*20}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}✨ @{username} BAŞARIYLA ALINDI! ✨{Style.RESET_ALL}")
                print(f"{Fore.GREEN}{'🎉'*20}{Style.RESET_ALL}")
                
                try:
                    import winsound
                    for _ in range(3):
                        winsound.Beep(2000, 300)
                        time.sleep(0.2)
                except:
                    print('\a\a\a')  
                
                return True
            else:

                page_source = self.driver.page_source.lower()
                if "username is taken" in page_source or "alınmış" in page_source:
                    print(f"{Fore.RED}✗ @{username} zaten alınmış!{Style.RESET_ALL}")
                elif "try again later" in page_source:
                    print(f"{Fore.YELLOW}⚠ Çok sık deneme! 5 dakika bekle.{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}✗ Claim başarısız!{Style.RESET_ALL}")
                
                return False
                
        except Exception as e:
            print(f"{Fore.RED}✗ Claim hatası: {e}{Style.RESET_ALL}")
            return False
    
    def auto_claim_process(self, target_username, check_interval=60):
        """Otomatik claim süreci"""
        print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'OTOMATİK USERNAME CLAIM SİSTEMİ':^60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Hedef: @{target_username}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Kontrol Aralığı: {check_interval} saniye{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
        
        attempt = 0
        start_time = time.time()
        
        while True:
            attempt += 1
            current_time = time.time()
            elapsed_minutes = int((current_time - start_time) / 60)
            
            print(f"\n{Fore.WHITE}{'─'*40}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}[Deneme #{attempt}] {time.strftime('%H:%M:%S')}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Geçen Süre: {elapsed_minutes} dakika{Style.RESET_ALL}")
            

            if self.check_username_availability(target_username):

                if self.claim_username(target_username):
                    return True
                else:
                    print(f"{Fore.YELLOW}Claim başarısız, devam ediliyor...{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}Username alınmış, tekrar kontrol edilecek...{Style.RESET_ALL}")
            
 
            delay = check_interval + random.randint(-10, 20)
            print(f"{Fore.YELLOW}⏳ {delay} saniye sonra tekrar...{Style.RESET_ALL}")
            
 
            for i in range(delay):
                if i % 10 == 0:
                    remaining = delay - i
                    print(f"{Fore.WHITE}   Kalan: {remaining}s{Style.RESET_ALL}")
                time.sleep(1)
    
    def run(self):
        """Ana program"""
        print(f"{Fore.GREEN}{'#'*60}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'TIKTOK USERNAME AUTO-CLAIMER':^60}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}{'Designed By Wertcia':^60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'#'*60}{Style.RESET_ALL}")
        

        print(f"\n{Fore.YELLOW}[1/4] ChromeDriver kuruluyor...{Style.RESET_ALL}")
        if not self.setup_chrome_driver():
            print(f"{Fore.RED}ChromeDriver kurulamadı!{Style.RESET_ALL}")
            return
        
   
        print(f"{Fore.YELLOW}[2/4] Giriş bilgileri alınıyor...{Style.RESET_ALL}")
        email, password = self.get_credentials()
        

        print(f"{Fore.YELLOW}[3/4] TikTok'a giriş yapılıyor...{Style.RESET_ALL}")
        if not self.login_to_tiktok(email, password):
            print(f"{Fore.RED}TikTok'a giriş yapılamadı!{Style.RESET_ALL}")
            self.driver.quit()
            return
        

        print(f"{Fore.YELLOW}[4/4] Claim ayarları...{Style.RESET_ALL}")
        target_username = input(f"\n{Fore.CYAN}Claim etmek istediğiniz username (@ olmadan): {Style.RESET_ALL}").strip()
        

        interval_input = input(f"{Fore.CYAN}Kontrol aralığı (saniye) [60]: {Style.RESET_ALL}").strip()
        check_interval = int(interval_input) if interval_input.isdigit() else 60
        
        if check_interval < 30:
            print(f"{Fore.YELLOW}⚠ Interval çok düşük! 60 saniye ayarlandı.{Style.RESET_ALL}")
            check_interval = 60
        

        print(f"\n{Fore.GREEN}✅ Sistem hazır! Otomatik claim başlatılıyor...{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}⚠ Chrome penceresini KAPATMAYIN!{Style.RESET_ALL}")
        
        try:
            success = self.auto_claim_process(target_username, check_interval)
            
            if success:
                print(f"\n{Fore.GREEN}{'✓'*60}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}{'İŞLEM BAŞARIYLA TAMAMLANDI!':^60}{Style.RESET_ALL}")
                print(f"{Fore.GREEN}{'✓'*60}{Style.RESET_ALL}")
            else:
                print(f"\n{Fore.YELLOW}Program durduruldu.{Style.RESET_ALL}")
                
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}⏹️  Program kullanıcı tarafından durduruldu.{Style.RESET_ALL}")
        except Exception as e:
            print(f"\n{Fore.RED}⚠ Beklenmeyen hata: {e}{Style.RESET_ALL}")
        

        finally:
            if self.driver:
                print(f"{Fore.YELLOW}Chrome kapatılıyor...{Style.RESET_ALL}")
                self.driver.quit()
            
            input(f"\n{Fore.GREEN}Çıkmak için ENTER'a basın...{Style.RESET_ALL}")

if __name__ == "__main__":
    bot = TikTokQuickClaim()
    bot.run()
