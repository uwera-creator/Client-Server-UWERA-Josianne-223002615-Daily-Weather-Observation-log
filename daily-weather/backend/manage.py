# Copyright (c) 2026 UWERA Josiane (Student ID: 223002615). All rights reserved.
# Project 105 - Daily Weather Observation Log
#!/usr/bin/env python
import os, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
from django.core.management import execute_from_command_line
execute_from_command_line(sys.argv)
