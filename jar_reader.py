import zipfile
import json
import toml
import os
from typing import Dict, Optional

class ModMetadata:
    def __init__(self, mod_id: str, name: str, version: str, loader: str):
        self.mod_id = mod_id
        self.name = name
        self.version = version
        self.loader = loader

    def __repr__(self):
        return f"<Mod {self.name} v{self.version} ({self.loader})>"

def read_jar_metadata(jar_path: str) -> Optional[ModMetadata]:
    """
    Читает метаданные из JAR-файла мода.
    Поддерживает: Fabric (fabric.mod.json), Forge/NeoForge (mods.toml), старый Forge (mcmod.info)
    """
    if not os.path.exists(jar_path):
        print(f"❌ Файл {jar_path} не найден")
        return None

    try:
        with zipfile.ZipFile(jar_path, 'r') as jar:
            # 1. Fabric / Quilt
            if 'fabric.mod.json' in jar.namelist():
                with jar.open('fabric.mod.json') as f:
                    data = json.load(f)
                    mod_id = data.get('id', 'unknown')
                    name = data.get('name', mod_id)
                    version = data.get('version', '0.0.0')
                    return ModMetadata(mod_id, name, version, 'fabric')

            # 2. Forge / NeoForge (mods.toml)
            for toml_file in ['META-INF/mods.toml', 'META-INF/neoforge.mods.toml']:
                if toml_file in jar.namelist():
                    with jar.open(toml_file) as f:
                        content = f.read().decode('utf-8')
                        data = toml.loads(content)
                        mods = data.get('mods', [])
                        if mods:
                            mod = mods[0]
                            mod_id = mod.get('modId', 'unknown')
                            name = mod.get('displayName', mod_id)
                            version = mod.get('version', '0.0.0')
                            loader = 'forge' if 'neoforge' not in toml_file else 'neoforge'
                            return ModMetadata(mod_id, name, version, loader)

            # 3. Старый Forge (mcmod.info)
            if 'mcmod.info' in jar.namelist():
                with jar.open('mcmod.info') as f:
                    content = f.read().decode('utf-8')
                    # mcmod.info может быть JSON или простым текстом
                    try:
                        data = json.loads(content)
                        if 'modList' in data:
                            mod = data['modList'][0]
                        else:
                            mod = data[0] if isinstance(data, list) else data
                        mod_id = mod.get('modid', 'unknown')
                        name = mod.get('name', mod_id)
                        version = mod.get('version', '0.0.0')
                        return ModMetadata(mod_id, name, version, 'forge_legacy')
                    except json.JSONDecodeError:
                        # Простой парсинг для старых форматов
                        lines = content.split('\n')
                        for line in lines:
                            if line.startswith('modid='):
                                mod_id = line.split('=')[1].strip()
                            elif line.startswith('name='):
                                name = line.split('=')[1].strip()
                            elif line.startswith('version='):
                                version = line.split('=')[1].strip()
                        return ModMetadata(mod_id, name, version, 'forge_legacy')

            print(f"⚠️  Не найдены метаданные в {jar_path}")
            return None

    except Exception as e:
        print(f"❌ Ошибка при чтении {jar_path}: {e}")
        return None