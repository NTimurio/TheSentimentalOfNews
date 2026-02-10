#!/usr/bin/env python3

import sys
import os
import importlib.util

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from src.gui import main as gui_main


def main():
    print("Запуск программы анализа новостей для инвестиционных рекомендаций...")
    print("Используя API ключ: 231a3eca9c5f4ec79b39ced92a2f66bd")
    print("Для получения рекомендаций введите название компании и количество дней в интерфейсе.")
    
    gui_main()


if __name__ == "__main__":
    main()