# admin_terminal.py
import database_manager as db

def show_menu():
    """Mostra o menu de ajuda."""
    print("\n--- Painel de Controle de Assinantes ---")
    print("Comandos disponíveis:")
    print("  add [Nome do Grupo]    - Adiciona um novo grupo à lista de envio.")
    print("  remove [Nome do Grupo] - Remove um grupo da lista.")
    print("  list                   - Mostra todos os grupos cadastrados.")
    print("  exit                   - Fecha o painel de controle.")
    print("-----------------------------------------")

def main_admin_panel():
    """Inicia o loop principal do painel de controle."""
    db.initialize_database()
    show_menu()
    
    while True:
        # Pega o comando do usuário
        user_input = input("Admin > ").strip()
        if not user_input:
            continue

        # Separa o comando dos argumentos
        parts = user_input.split(" ", 1)
        command = parts[0].lower()
        
        target = ""
        if len(parts) > 1:
            target = parts[1]

        # Processa os comandos
        if command == "add":
            if target:
                db.add_subscriber(target)
            else:
                print("⚠️ Uso: add [Nome do Grupo]")
        
        elif command == "remove":
            if target:
                db.remove_subscriber(target)
            else:
                print("⚠️ Uso: remove [Nome do Grupo]")

        elif command == "list":
            subscribers = db.get_all_subscribers()
            if subscribers:
                print("\n--- Lista de Grupos Assinantes ---")
                for sub in subscribers:
                    print(f"  - {sub}")
                print("---------------------------------")
            else:
                print("ℹ️ A lista de assinantes está vazia.")

        elif command == "help":
            show_menu()

        elif command == "exit" or command == "sair":
            print("Fechando o painel de controle. Até mais!")
            break
        
        else:
            print(f"❓ Comando '{command}' desconhecido. Digite 'help' para ver as opções.")

if __name__ == "__main__":
    main_admin_panel()
