# Kaggle client for the scripts in this folder. Reads your own token from ~/.kaggle/access_token or KAGGLE_API_TOKEN; never commit it.
from kaggle.api.kaggle_api_extended import KaggleApi
def api(): a=KaggleApi(); a.authenticate(); return a,a.config_values[a.CONFIG_NAME_USER]
