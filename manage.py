"""La télécommande du projet. Exemple : python manage.py runserver"""
import os
import sys


def main():
    # On dit à Django où se trouvent les réglages du projet.
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cantine.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
