import os
from jar_reader import read_jar_metadata
from api_client import get_latest_version

def check_updates(mods_folder="./mods"):
    """Проверяет наличие обновлений для всех модов в папке"""
    jar_files = [f for f in os.listdir(mods_folder) if f.endswith('.jar')]
    if not jar_files:
        print("📭 В папке нет JAR-файлов.")
        return

    print(f"\n🔍 Проверка обновлений для {len(jar_files)} модов...\n")

    for jar_file in jar_files:
        path = os.path.join(mods_folder, jar_file)
        metadata = read_jar_metadata(path)
        if not metadata:
            print(f"❌ Не удалось прочитать {jar_file}")
            continue

        # Ищем последнюю версию для версии игры 1.20.1 (можно вынести в настройки)
        latest = get_latest_version(metadata.mod_id, "1.20.1", metadata.loader)
        if latest:
            latest_version = latest.get("version_number", "0.0.0")
            if latest_version != metadata.version:
                print(f"🔄 {metadata.name}: {metadata.version} → {latest_version}")
            else:
                print(f"✅ {metadata.name}: уже актуальный ({metadata.version})")
        else:
            print(f"⚠️  Не найдено версий для {metadata.name} (возможно, мод не на Modrinth)")

def main():
    mods_folder = "./mods"

    if not os.path.exists(mods_folder):
        os.makedirs(mods_folder)
        print(f"📁 Создана папка {mods_folder}. Положите туда JAR-файлы модов.")
        return

    jar_files = [f for f in os.listdir(mods_folder) if f.endswith('.jar')]

    if not jar_files:
        print("📭 В папке нет JAR-файлов.")
        return

    print(f"📦 Найдено {len(jar_files)} модов:\n")

    for jar_file in jar_files:
        path = os.path.join(mods_folder, jar_file)
        metadata = read_jar_metadata(path)
        if metadata:
            print(f"✅ {metadata}")
        else:
            print(f"❌ Не удалось прочитать {jar_file}")

    # Запускаем проверку обновлений
    check_updates(mods_folder)

if __name__ == "__main__":
    main()