import os
import sys
import logging
import time
import shutil

LOG_FILE = "file_automation.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def get_user_choice(prompt, valid_choices):
    while True:
        val = input(prompt).strip().lower()
        if val in valid_choices:
            return val
        logger.warning("Invalid input: '%s'. Valid options: %s", val, ", ".join(valid_choices))


def get_path(prompt):
    while True:
        path = input(prompt).strip()
        if os.path.isdir(path):
            return path
        logger.error("Directory not found: %s", path)
        print(f"Directory does not exist: {path}")


def organize_files(target_dir):
    logger.info("===== ORGANIZE: %s =====", target_dir)
    try:
        items = [f for f in os.listdir(target_dir) if os.path.isfile(os.path.join(target_dir, f))]
        if not items:
            logger.info("No files found to organize.")
            print("No files found.")
            return

        for f in items:
            ext = os.path.splitext(f)[1].lower() or "no_extension"
            folder = os.path.join(target_dir, ext.lstrip(".") if ext != "no_extension" else "no_extension")
            os.makedirs(folder, exist_ok=True)
            shutil.move(os.path.join(target_dir, f), os.path.join(folder, f))
            logger.info("Moved '%s' -> '%s'", f, folder)

        print(f"Organized {len(items)} file(s) by extension.")
        logger.info("Organized %d file(s) successfully.", len(items))

    except PermissionError as e:
        logger.error("Permission denied: %s", e)
    except OSError as e:
        logger.error("OS error during organize: %s", e)
    except Exception as e:
        logger.exception("Unexpected error during organize: %s", e)


def rename_files(target_dir):
    logger.info("===== RENAME: %s =====", target_dir)
    try:
        items = sorted([f for f in os.listdir(target_dir) if os.path.isfile(os.path.join(target_dir, f))])
        if not items:
            logger.info("No files to rename.")
            print("No files found.")
            return

        print(f"Found {len(items)} file(s).")
        prefix = input("Enter prefix (leave blank for none): ").strip()
        suffix = input("Enter suffix (leave blank for none): ").strip()
        start_num = input("Start numbering from (default 1): ").strip()
        start_num = int(start_num) if start_num.isdigit() else 1

        for idx, f in enumerate(items, start=start_num):
            name, ext = os.path.splitext(f)
            new_name = f"{prefix}{name}{suffix}_{idx}{ext}" if prefix or suffix else f"{name}_{idx}{ext}"
            src = os.path.join(target_dir, f)
            dst = os.path.join(target_dir, new_name)
            os.rename(src, dst)
            logger.info("Renamed '%s' -> '%s'", f, new_name)

        print(f"Renamed {len(items)} file(s).")
        logger.info("Renamed %d file(s) successfully.", len(items))

    except PermissionError as e:
        logger.error("Permission denied: %s", e)
    except OSError as e:
        logger.error("OS error during rename: %s", e)
    except Exception as e:
        logger.exception("Unexpected error during rename: %s", e)


def clean_directory(target_dir):
    logger.info("===== CLEAN: %s =====", target_dir)
    try:
        removed_files = 0
        removed_dirs = 0

        items = os.listdir(target_dir)
        for item in items:
            full_path = os.path.join(target_dir, item)
            if os.path.isfile(full_path) and os.path.getsize(full_path) == 0:
                os.remove(full_path)
                logger.info("Removed empty file: '%s'", item)
                removed_files += 1

        for item in os.listdir(target_dir):
            full_path = os.path.join(target_dir, item)
            if os.path.isdir(full_path):
                try:
                    os.rmdir(full_path)
                    logger.info("Removed empty dir: '%s'", item)
                    removed_dirs += 1
                except OSError:
                    pass

        print(f"Removed {removed_files} empty file(s) and {removed_dirs} empty folder(s).")
        logger.info("Clean complete: %d files, %d dirs", removed_files, removed_dirs)

    except PermissionError as e:
        logger.error("Permission denied: %s", e)
    except OSError as e:
        logger.error("OS error during clean: %s", e)
    except Exception as e:
        logger.exception("Unexpected error during clean: %s", e)


def main():
    print("=" * 50)
    print("     FILE AUTOMATION SCRIPT")
    print("=" * 50)
    logger.info("Script started.")

    while True:
        print("\n[1] Organize files by extension")
        print("[2] Bulk rename files")
        print("[3] Clean empty files & folders")
        print("[4] Exit")

        choice = get_user_choice("Select option (1-4): ", {"1", "2", "3", "4"})

        if choice == "4":
            logger.info("User exited.")
            print("Goodbye!")
            break

        target_dir = get_path("Enter directory path: ")

        if choice == "1":
            organize_files(target_dir)
        elif choice == "2":
            rename_files(target_dir)
        elif choice == "3":
            clean_directory(target_dir)

    logger.info("Script ended.")


if __name__ == "__main__":
    main()
