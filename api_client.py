import requests
from typing import Optional, List, Dict

MODRINTH_API = "https://api.modrinth.com/v2"

def search_mod(query: str) -> Optional[Dict]:
    """Ищет мод по названию или ID"""
    url = f"{MODRINTH_API}/search"
    params = {"query": query, "limit": 1}
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        if data.get("hits"):
            return data["hits"][0]
    return None

def get_mod_versions(mod_id: str, game_version: str = "1.20.1") -> List[Dict]:
    """Получает список версий мода для конкретной версии Minecraft"""
    url = f"{MODRINTH_API}/project/{mod_id}/version"
    params = {"game_versions": f'["{game_version}"]'}
    response = requests.get(url, params=params)
    if response.status_code == 200:
        return response.json()
    return []

def get_latest_version(mod_id: str, game_version: str = "1.20.1", loader: str = "fabric") -> Optional[Dict]:
    """Получает последнюю версию мода для указанной версии игры и загрузчика"""
    versions = get_mod_versions(mod_id, game_version)
    # Фильтруем по загрузчику
    filtered = [v for v in versions if loader in v.get("loaders", [])]
    if not filtered:
        return None
    # Сортируем по дате выхода (новые сверху)
    sorted_versions = sorted(filtered, key=lambda v: v.get("date_published", ""), reverse=True)
    return sorted_versions[0]