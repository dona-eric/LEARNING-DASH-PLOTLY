import os
import logging
import yaml
import pandas as pd
import logging.config

# Définir la racine du projet
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Configurer les logs depuis logging.yaml
def setup_logging(default_path="config/logging.yaml"):
    config_path = os.path.join(root_dir, default_path)
    try:
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f.read())
                logging.config.dictConfig(config)
        else:
            logging.warning("Fichier logging.yaml non trouvé. Configuration par défaut appliquée.")
    except Exception as e:
        logging.error(f"Erreur lors de la configuration des logs : {e}")

# Charger le fichier de configuration général
def load_config(filename: str = "config.yaml") -> dict:
    """
    Args:
        filename (str): Nom du fichier de configuration à charger.
    Returns:
        dict: Contenu du fichier de configuration."""

    config_path = os.path.join(root_dir, "config", filename)
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


# Initialisation globale au chargement du module
setup_logging()
logger = logging.getLogger("DASHBOARD_PLOTLY_DASH")
config = load_config()

# Fonction pour charger un fichier CSV depuis un chemin relatif (défini dans config)
def load_csv() -> pd.DataFrame:
    """
    Charge un fichier CSV défini dans config.yaml -> paths -> file_data
    """
    data_path = os.path.join(root_dir, config['paths']['file_data'])
    try:
        df = pd.read_csv(data_path)
        """for chunk in df:
            print(chunk)"""
        logger.info(f"CSV chargé depuis {data_path}")
        return df
    except FileNotFoundError:
        logger.error(f"Fichier CSV non trouvé : {data_path}")
    except Exception as e:
        logger.exception(f"Erreur lors du chargement du fichier CSV : {e}")
