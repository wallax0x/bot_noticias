# enviador_de_noticias.py 
import schedule, time, pyperclip, sys, requests, datetime, os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import database_manager as db

# --- CONFIGURAÇÕES ---
API_KEY = "199f4e250b9c47468f55c0883f363f5b" #gere no site
QUERY = "coisas do mundo"

# --- FUNÇÃO DA API (Simplificada) ---
def formatar_noticias_texto():
    """Busca as notícias na API e retorna apenas a mensagem de texto formatada."""
    from_date = (datetime.date.today() - datetime.timedelta(days=2)).isoformat()
    url = (f"https://newsapi.org/v2/everything?q={QUERY}&from={from_date}&sortBy=publishedAt&language=pt&apiKey={API_KEY}")
    try:
        response = requests.get(url)
        articles = response.json().get("articles", [])
        if not articles:
            return "Nenhuma notícia encontrada hoje."
        
        # Formata o texto
        formatted_news = [f"🗞️ *Últimas Notícias sobre {QUERY.title()}* 🗞️\n"]
        for article in articles[:3]:
            formatted_news.append(f"\n*{article.get('title')}*\nFonte: {article.get('source', {}).get('name')}\nLeia mais: {article.get('url')}\n")
        
        return "\n".join(formatted_news)
    except Exception as e:
        return f"Ocorreu um erro na API: {e}"

# --- FUNÇÃO PRINCIPAL DE ENVIO (Simplificada) ---
def send_news_task():
    print(f"[{time.ctime()}] INICIANDO TAREFA DE ENVIO DE TEXTO...")
    subscribers = db.get_all_subscribers()
    if not subscribers:
        print(f"Nenhum grupo na lista para envio. Tarefa encerrada.")
        return
    
    message_text = formatar_noticias_texto()

    options = webdriver.ChromeOptions()
    options.add_argument("user-data-dir=./user_data")
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 60)
    try:
        driver.get("https://web.whatsapp.com")
        wait.until(EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]')))
        
        for group in subscribers:
            try:
                print(f"--> Enviando para: {group}")
                # Encontra e clica no grupo
                wait.until(EC.element_to_be_clickable((By.XPATH, f'//span[@title="{group}"]'))).click()
                
                # Encontra a caixa de mensagem
                message_box = wait.until(EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]')))
                
                # Copia, cola e envia a mensagem
                pyperclip.copy(message_text)
                message_box.click()
                time.sleep(1) # Pequena pausa para garantir o foco
                
                if sys.platform == "darwin": # macOS
                    message_box.send_keys(Keys.COMMAND, "v")
                else: # Windows/Linux
                    message_box.send_keys(Keys.CONTROL, "v")
                
                time.sleep(1) # Pausa para processar a colagem
                message_box.send_keys(Keys.ENTER)
                
                print(f"--> Enviado com sucesso para {group}.")
                time.sleep(5) # Pausa entre o envio para grupos diferentes
            except Exception as e:
                print(f"!! Erro ao enviar para {group}: {e}")
    finally:
        driver.quit()
        print(f"[{time.ctime()}] TAREFA CONCLUÍDA.")

# --- AGENDAMENTO ---
schedule.every(4).hours.do(send_news_task)

print(">>> Bot de Notícias (Enviador - Apenas Texto) iniciado. <<<")
send_news_task() # Roda uma vez ao iniciar
while True:
    schedule.run_pending()
    time.sleep(60)