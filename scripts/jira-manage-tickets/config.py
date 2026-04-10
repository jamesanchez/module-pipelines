# Jira Configuration - Share Library
# Este archivo contiene la configuración para los scripts de Jira
# Copiar o ajustar según sea necesario para cada entorno

import os
from dotenv import load_dotenv

# Cargar variables de entorno desde archivo .env
load_dotenv()

# Jira Configuration
JIRA_TOKEN = os.getenv("JIRA_TOKEN", "")
JIRA_DOMAIN = os.getenv("JIRA_DOMAIN", "redlook.atlassian.net")
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "jsanchez@sensia-solutions.com")

# Valid active statuses for pipeline execution
ACTIVE_STATUSES=[
    "1 - TO DO", 
    "2 - EN CURSO",
    "3 - EN REVISION",
    "4 - EN TEST", 
    "5 - EN PRUEBAS",
    "4 - MEZCLADO Y PREPARADO",
    "0 - ON HOLD"
]

# Terminal statuses (should not allow pipeline)
TERMINAL_STATUSES=[
    "6 - FINALIZADA",
    "6 - NO PROCEDE", 
    "0 - NO DEFINIDA"
]

# Workflow transitions mapping
WORKFLOW_TRANSITIONS={
    "TO_DO": "51",           # TO DO -> EN CURSO
    "TO_CURSO": "71",        # EN CURSO -> TRABAJO TERMINADO
    "TO_MERGE": "111",       # TRABAJO TERMINADO -> MEZCLADO Y PREPARADO
    "TO_TEST": "81",         # MEZCLADO Y PREPARADO -> EN PRUEBAS
    "TO_FINAL": "101"        # EN PRUEBAS -> FINALIZADA
}

# Projects to include in ticket listings
PROJECT_KEYS=[
    "MYD", "ELE", "PQI", "SP", "PLS", "DE", "IBIS", "BRIG", 
    "CSI", "AT", "CQC", "GDP", "PROYEC", "RLKB", "CS", "RPR"
]

# Epic for test tickets
TEST_EPIC="RLKB-5399"

# User account ID (for assigning tickets)
USER_ACCOUNT_ID = os.getenv("USER_ACCOUNT_ID", "712020:27dc25b1-e15a-428e-9860-74138abe1640")
