import os
import requests
from typing import Optional, List, Dict

CURSEFORGE_API_BASE = "https://api.curseforge.com/v1"

class CurseForgeClient:
    def __init__(self, api_key: Optional[str] = None):
        """
        Инициализация клиента CurseForge.
        API-ключ можно передать явно или задать через переменную окружения CURSEFORGE_API_KEY
        """
        self.api_key = api_key or os.getenv("CURSEFORGE_API_KEY")
        if not self.api_key:
            raise ValueError("❌ API-ключ CurseForge не найден! Укажи его или установи переменную CURSEFORGE_API_KEY")

        self.headers = {
            "x-api-key": self.api_key,
            "Accept": "application/json"
        }

    def search_mods(self, query: str, game_id: int = 432, game_version: str = "1.20.1", loader: Optional[str] = None) -> List[Dict]:
        """
        Ищет моды на CurseForge.
        game_id = 432 — это Minecraft
        """
        url = f"{CURSEFORGE_API_BASE}/mods/search"
        params = {
            "gameId": game_id,
            "searchFilter": query,
            "gameVersion": game_version,
            "pageSize": 10
        }
        # Если указан загрузчик, добавляем фильтр
        if loader:
            loader_map = {
                "fabric": 4,
                "forge": 1,
                "neoforge": 6,
                "quilt": 5
            }
            if loader.lower() in loader_map:
                params["modLoaderType"] = loader_map[loader.lower()]

        response = requests.get(url, headers=self.headers, params=params)
        if response.status_code == 200:
            data = response.json().get("data", [])
            # Форматируем результат как список модов
            return [
                {
                    "id": mod["id"],
                    "name": mod["name"],
                    "slug": mod["slug"],
                    "summary": mod.get("summary", ""),
                    "downloads": mod.get("downloadCount", 0),
                    "latest_version": None  # надо будет получать отдельно
                }
                for mod in data
            ]
        else:
            print(f"❌ Ошибка CurseForge API: {response.status_code}")
            print(response.text)
            return []

    def get_mod_files(self, mod_id: int, game_version: str = "1.20.1", loader: Optional[str] = None) -> List[Dict]:
        """
        Получает список файлов для конкретного мода.
        Возвращает все версии, отсортированные по дате.
        """
        url = f"{CURSEFORGE_API_BASE}/mods/{mod_id}/files"
        params = {"gameVersion": game_version}
        if loader:
            loader_map = {"fabric": 4, "forge": 1, "neoforge": 6}
            if loader.lower() in loader_map:
                params["modLoaderType"] = loader_map[loader.lower()]

        response = requests.get(url, headers=self.headers, params=params)
        if response.status_code == 200:
            files = response.json().get("data", [])
            # Сортируем по дате выхода (новые сверху)
            return sorted(files, key=lambda f: f.get("fileDate", ""), reverse=True)
        else:
            print(f"❌ Ошибка при получении файлов для мода {mod_id}: {response.status_code}")
            return []

    def get_mod_file_download_url(self, mod_id: int, file_id: int) -> Optional[str]:
        """
        Получает прямую ссылку на скачивание файла мода
        """
        url = f"{CURSEFORGE_API_BASE}/mods/{mod_id}/files/{file_id}/download-url"
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            return response.json().get("data")
        else:
            print(f"❌ Не удалось получить ссылку для {mod_id}/{file_id}: {response.status_code}")
            return None

    def search_mod_by_slug(self, slug: str) -> Optional[Dict]:
        """Ищет мод по slug (короткому имени)"""
        url = f"{CURSEFORGE_API_BASE}/mods/search"
        params = {"gameId": 432, "slug": slug}
        response = requests.get(url, headers=self.headers, params=params)
        if response.status_code == 200:
            data = response.json().get("data", [])
            if data:
                return data[0]
        return None

    def get_mod_files_by_mod_id(self, mod_id: int, game_version: str = "1.20.1", loader: Optional[str] = None) -> List[Dict]:
        """
        Получает файлы мода по его ID.
        """
        url = f"{CURSEFORGE_API_BASE}/mods/{mod_id}/files"
        params = {"gameVersion": game_version}
        if loader:
            loader_map = {"fabric": 4, "forge": 1, "neoforge": 6}
            if loader.lower() in loader_map:
                params["modLoaderType"] = loader_map[loader.lower()]

        response = requests.get(url, headers=self.headers, params=params)
        if response.status_code == 200:
            return response.json().get("data", [])
        else:
            print(f"❌ Ошибка CurseForge API: {response.status_code}")
            return []