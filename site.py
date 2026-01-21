from scraping_sites.g1 import Globo
from scraping_sites.exame import Exame
from scraping_sites.bbc import Bbc
from scraping_sites.usp import Usp

from datetime import datetime
from threading import Thread, Lock, Event
import time
import os
from typing import Final


class Site:
    AVAILABLE_SITES: Final = ("g1", "bbc", "usp", "exame")

    def __init__(self):
        self.lock = Lock()
        self.news = []

        self._dict_sites = {
            "g1": Globo(),
            "bbc": Bbc(),
            "usp": Usp(),
            "exame": Exame()
        }

        self.actived_sites = list(self.AVAILABLE_SITES)
        self.unactived_sites = []

        self.screen = 0
        self.kill = Event()

        self.site_index = [{site: index} for index, site in enumerate(self.AVAILABLE_SITES)]
        self.news_thread = Thread(target=self.update_news)
        self.news_thread.start()

    # ===================== NEWS UPDATE =====================

    def update_news(self):
        while not self.kill.is_set():
            with self.lock:
                sites = list(self.actived_sites)

            for site in sites:
                try:
                    self._dict_sites[site]._update_news()
                except Exception as e:
                    print(f"Erro ao atualizar {site}: {e}")
                    continue

                site_news = list(self._dict_sites[site].news)

                for item in site_news:
                    news_item = {
                        "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "fonte": site,
                        "materia": item["titulo"],
                        "link": item["link"]
                    }

                    with self.lock:
                        if not any(
                            n["link"] == item["link"] and n["fonte"] == site
                            for n in self.news
                        ):
                            self.news.append(news_item)

            with self.lock:
                self.news.sort(key=lambda d: d["data"], reverse=True)

            time.sleep(60)

    # ===================== SITE MANAGEMENT =====================

    def update_list_actived_sites(self):
        while True:
            os.system('cls' if os.name == 'nt' else 'clear')

            print("Sites ativos:")
            for site in self.actived_sites:
                print(f"{self.AVAILABLE_SITES.index(site) + 1}. {site}")

            print("\nSites inativos:")
            for site in self.unactived_sites:
                print(f"{self.AVAILABLE_SITES.index(site) + 1}. {site}")

            print("\nDigite o número do site ou 0 para voltar")
            cmd = input(">> ")

            if not cmd.isdigit():
                continue

            cmd = int(cmd)

            if cmd == 0:
                self.screen = 0
                return

            if cmd < 1 or cmd > len(self.AVAILABLE_SITES):
                continue

            site = self.AVAILABLE_SITES[cmd - 1]

            with self.lock:
                if self.screen == 2 and site in self.unactived_sites:
                    self.unactived_sites.remove(site)
                    self.actived_sites.append(site)
                    self.actived_sites = self.sort_list_actived_sites(self.actived_sites)
                    self.unactived_sites = self.sort_list_actived_sites(self.unactived_sites)

                elif self.screen == 3 and site in self.actived_sites:
                    self.actived_sites.remove(site)
                    self.unactived_sites.append(site)
                    self.actived_sites = self.sort_list_actived_sites(self.actived_sites)
                    self.unactived_sites = self.sort_list_actived_sites(self.unactived_sites)
    
    def sort_list_actived_sites(self, list_sites: list):
        new_list = []
        if len(list_sites) <= 1 :
            return list_sites
        for item in self.site_index:
            for key in item:
                if key in list_sites:
                    new_list.append(key)
        return new_list
            
    # ===================== UI =====================

    def show_interface(self, screen=0):
        os.system('cls' if os.name == 'nt' else 'clear')

        if not str(screen).isdigit():
            return

        screen = int(screen)

        match screen:
            case 0:
                self.screen = 0
                print("Bordignon News\n")
                print("0. Home")
                print("1. Ver notícias")
                print("2. Ativar sites")
                print("3. Desativar sites")
                print("4. Sair")

            case 1:
                self.screen = 1
                with self.lock:
                    for n in self.news:
                        print(
                            f"Data: {n['data']} \n[{n['fonte']}]\n"
                            f"Título: {n['materia']} \nLink: {n['link']}",
                            end="\n\n"
                        )
                input("\nEnter para voltar")
                self.screen = 0

            case 2:
                self.screen = 2
                self.update_list_actived_sites()

            case 3:
                self.screen = 3
                self.update_list_actived_sites()

            case 4:
                print("Saindo do programa...")
                time.sleep(1)
                self.stop()

    def listen_commands(self):
        while not self.kill.is_set():
            if self.screen == 0:
                self.show_interface()
                self.show_interface(input("> "))

    def stop(self):
        self.kill.set()


# ===================== MAIN =====================

site = Site()

try:
    site.listen_commands()
except KeyboardInterrupt:
    site.stop()
    site.news_thread.join()
